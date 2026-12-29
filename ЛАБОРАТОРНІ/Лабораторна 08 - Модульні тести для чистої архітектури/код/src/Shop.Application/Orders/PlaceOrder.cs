using FluentValidation;
using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>ВВ-2 «Оформити замовлення». Ціни клієнт не надсилає: їх фіксує система.</summary>
public sealed record PlaceOrderCommand(
    int StoreId, string Name, string Phone, string Email, IReadOnlyList<CartLine> Lines)
    : IRequest<PlaceOrderResult>;

public sealed record CartLine(string Sku, int Quantity);

/// <summary>Або номер замовлення, або перелік товарів, яких бракує.</summary>
public sealed record PlaceOrderResult(
    string? OrderNumber, string? PaymentPage, IReadOnlyList<Shortage> Shortages);

public sealed class PlaceOrderValidator : AbstractValidator<PlaceOrderCommand>
{
    public PlaceOrderValidator()
    {
        RuleFor(c => c.StoreId).GreaterThan(0).WithName("Магазин");
        RuleFor(c => c.Name).NotEmpty().MaximumLength(100).WithName("Ім'я");
        RuleFor(c => c.Phone).Must(p => PhoneNumber.TryParse(p, out _))
            .WithMessage("Номер телефону має вигляд +380XXXXXXXXX");
        RuleFor(c => c.Email).Cascade(CascadeMode.Stop).NotEmpty().WithName("Пошта").EmailAddress();
        RuleFor(c => c.Lines).NotEmpty().WithName("Кошик")
            .Must(lines => lines is null || lines.Count <= Order.MaxItems)
            .WithMessage($"У кошику не більше {Order.MaxItems} різних товарів");
        RuleForEach(c => c.Lines).ChildRules(line =>
        {
            line.RuleFor(l => l.Sku).NotEmpty().WithName("Артикул");
            line.RuleFor(l => l.Quantity).InclusiveBetween(1, OrderItem.MaxQuantity).WithName("Кількість");
        });
    }
}

public sealed class PlaceOrderHandler(
    IProductRepository products, IOrderRepository orders, IStock stock,
    IUnitOfWork unitOfWork, IPaymentGateway bank, TimeProvider clock)
    : IRequestHandler<PlaceOrderCommand, PlaceOrderResult>
{
    public async Task<PlaceOrderResult> Handle(PlaceOrderCommand command, CancellationToken ct)
    {
        var items = new List<OrderItem>();
        foreach (var line in command.Lines)
        {
            var product = await products.FindAsync(line.Sku, ct)
                ?? throw new NotFoundException("Товар", line.Sku);
            items.Add(new OrderItem(product.Sku, product.Name, product.Price, line.Quantity));
        }

        var recipient = new Recipient(
            command.Name, PhoneNumber.Parse(command.Phone), command.Email);
        var number = await orders.NextNumberAsync(ct);
        var order = Order.Place(number, command.StoreId, recipient, items, clock.GetUtcNow());

        var shortages = await stock.TryReserveAsync(number, command.StoreId, order.Items, ct);
        if (shortages.Count > 0)
            return new PlaceOrderResult(null, null, shortages);                // 4а: не створюємо

        orders.Add(order);
        await unitOfWork.SaveChangesAsync(ct);
        return new PlaceOrderResult(number, await TryStartPaymentAsync(order, ct), []);
    }

    // Банк уже поза транзакцією: якщо він мовчить, замовлення лишається й чекає на оплату.
    private async Task<string?> TryStartPaymentAsync(Order order, CancellationToken ct)
    {
        try
        {
            return await bank.StartAsync(order.Number, order.Total(), ct);
        }
        catch (TimeoutException)
        {
            return null;
        }
    }
}
