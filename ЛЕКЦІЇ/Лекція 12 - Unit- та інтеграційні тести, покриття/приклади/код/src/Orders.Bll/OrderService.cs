using FluentValidation;

namespace Orders.Bll;

public record NewOrder(int StoreId, string Phone, IReadOnlyList<Line> Lines);
public record PlaceResult(string? Number, string? PaymentPage, IReadOnlyList<Shortage> Shortages);

public class NewOrderValidator : AbstractValidator<NewOrder>
{
    public NewOrderValidator()
    {
        RuleFor(o => o.StoreId).GreaterThan(0);
        RuleFor(o => o.Phone).Matches(@"^\+380\d{9}$").WithMessage("Телефон у форматі +380XXXXXXXXX");
        RuleFor(o => o.Lines).NotEmpty().WithMessage("Кошик порожній");
        RuleFor(o => o.Lines.Count).LessThanOrEqualTo(50).WithMessage("Не більше ніж 50 товарів");
        RuleForEach(o => o.Lines).ChildRules(l => l.RuleFor(x => x.Quantity).InclusiveBetween(1, 99));
    }
}

/// <summary>Веде сценарій: перевірити, зарезервувати, зберегти, звернутися до банку.</summary>
public class OrderService(ICatalog catalog, IStock stock, IOrderRepository orders, IPaymentGateway bank,
                          INotifier notifier, INumbers numbers, IValidator<NewOrder> validator, TimeProvider clock)
{
    public static readonly TimeSpan Reserve = TimeSpan.FromMinutes(30);      // ФВ-4

    public async Task<PlaceResult> PlaceAsync(NewOrder request)
    {
        await validator.ValidateAndThrowAsync(request);
        var order = new Order(numbers.Next(), request.StoreId, request.Phone, clock.GetUtcNow() + Reserve);
        foreach (var line in request.Lines)
        {
            var product = await catalog.FindAsync(line.Sku) ?? throw new NotFoundException($"товар {line.Sku}");
            order.AddItem(new OrderItem(product.Sku, product.Name, product.Price, line.Quantity));
        }
        var shortages = await stock.TryReserveAsync(request.Lines);
        if (shortages.Count > 0) return new PlaceResult(null, null, shortages);
        await orders.AddAsync(order);
        var page = await bank.StartAsync(order.Number, order.Total());
        return new PlaceResult(order.Number, page, []);
    }

    public async Task<PaymentOutcome> ConfirmPaymentAsync(string number, Payment payment)
    {
        var order = await Get(number);
        var outcome = order.RegisterPayment(payment);
        await orders.SaveAsync();
        if (outcome == PaymentOutcome.Accepted)
            await notifier.SendAsync(order.Phone, $"Замовлення {number} оплачено");
        else if (outcome == PaymentOutcome.RefundNeeded)
            await bank.RefundAsync(payment.OperationId, payment.Amount);
        return outcome;
    }

    public async Task CancelAsync(string number)
    {
        var order = await Get(number);
        order.Cancel();
        await orders.SaveAsync();
        await stock.ReleaseAsync(LinesOf(order));
    }

    public async Task ChangePhoneAsync(string number, string phone)
    {
        (await Get(number)).ChangePhone(phone);
        await orders.SaveAsync();
    }

    public async Task<int> CancelExpiredAsync()
    {
        var now = clock.GetUtcNow();
        int count = 0;
        foreach (var order in await orders.OverdueAsync(now))
        {
            if (!order.Expire(now)) continue;
            await orders.SaveAsync();
            await stock.ReleaseAsync(LinesOf(order));
            count++;
        }
        return count;
    }

    private async Task<Order> Get(string number) =>
        await orders.FindAsync(number) ?? throw new NotFoundException($"замовлення {number}");

    private static List<Line> LinesOf(Order o) => [.. o.Items.Select(i => new Line(i.Sku, i.Quantity))];
}
