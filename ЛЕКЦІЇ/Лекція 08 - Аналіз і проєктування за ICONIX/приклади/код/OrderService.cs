namespace Shop;

public record PlaceResult(string? OrderNumber, string? PaymentPage, IReadOnlyList<Shortage> Shortages);

/// <summary>Координатор варіантів ВВ-2 і ВВ-3. Сам правил не знає, лише веде сценарій.</summary>
public class OrderService
{
    private readonly ICartStore carts;
    private readonly IStock stock;
    private readonly IOrderRepository orders;
    private readonly IPaymentGateway bank;
    private readonly INotifier notifier;
    private readonly PickupCodes codes;
    private readonly IClock clock;

    public OrderService(ICartStore carts, IStock stock, IOrderRepository orders, IPaymentGateway bank,
                        INotifier notifier, PickupCodes codes, IClock clock)
    { this.carts = carts; this.stock = stock; this.orders = orders; this.bank = bank; this.notifier = notifier; this.codes = codes; this.clock = clock; }

    public PlaceResult PlaceOrder(string cartId, int storeId, Recipient recipient)
    {
        var lines = carts.Lines(cartId);                                        // 1
        if (lines.Count == 0) throw new InvalidOperationException("Кошик порожній");
        var until = clock.Now.AddMinutes(30);
        var order = new Order(orders.NextNumber(), cartId, storeId, recipient, until);  // 2
        foreach (var l in lines)
            order.AddItem(new OrderItem(l.Sku, l.Name, l.Price, l.Quantity));   // 3: ціну зафіксовано
        var shortages = stock.TryReserve(order.Number, storeId, lines, until);  // 4
        if (shortages.Count > 0) return new PlaceResult(null, null, shortages); // 4а
        orders.Save(order);                                                     // 5
        var page = bank.Start(order.Number, order.Total());                     // 6
        return new PlaceResult(order.Number, page, shortages);
    }

    public PaymentOutcome ConfirmPayment(string orderNumber, Payment payment)
    {
        var order = orders.Find(orderNumber) ?? throw new KeyNotFoundException(orderNumber);
        var outcome = order.RegisterPayment(payment);
        if (outcome == PaymentOutcome.Accepted) order.AssignCode(codes.Next(order.StoreId));
        orders.Save(order);
        if (outcome == PaymentOutcome.Accepted)
        {
            carts.Clear(order.CartId);
            notifier.Send(order.Recipient, $"Замовлення {order.Number} оплачено. Код видачі {order.PickupCode}");
        }
        else if (outcome == PaymentOutcome.Rejected && order.CanBePaid(clock.Now))
            notifier.Send(order.Recipient, $"Банк відхилив оплату {order.Number}. Резерв діє до {order.ReservedUntil:HH:mm}");
        else if (outcome == PaymentOutcome.RefundNeeded)
        {
            bank.Refund(payment.OperationId, payment.Amount);
            notifier.Send(order.Recipient, $"Кошти за {order.Number} повертаємо на вашу картку");
        }
        return outcome;
    }

    public string RetryPayment(string orderNumber)
    {
        var order = orders.Find(orderNumber) ?? throw new KeyNotFoundException(orderNumber);
        if (!order.CanBePaid(clock.Now)) throw new InvalidOperationException("Строк резерву минув");
        return bank.Start(order.Number, order.Total());
    }

    public int CancelExpired()
    {
        int n = 0;
        foreach (var order in orders.Unpaid())
        {
            if (!order.Expire(clock.Now)) continue;
            stock.Release(order.Number);
            orders.Save(order);
            notifier.Send(order.Recipient, $"Замовлення {order.Number} скасовано: оплати не було 30 хвилин");
            n++;
        }
        return n;
    }
}

/// <summary>Код видачі: чотири цифри, неповторні серед невиданих замовлень магазину (ФВ-8.1).</summary>
public class PickupCodes
{
    private readonly ICodeSource source;
    private readonly IOrderRepository orders;
    public PickupCodes(ICodeSource source, IOrderRepository orders) { this.source = source; this.orders = orders; }
    public string Next(int storeId)
    {
        for (int i = 0; i < 1000; i++)
        {
            string code = source.NewCode();
            if (!orders.IsCodeInUse(storeId, code)) return code;
        }
        throw new InvalidOperationException("Вільний код не знайдено");
    }
}

public record CheckoutForm(string CartId, int StoreId, string Name, string Phone, string Email);

/// <summary>Системний контролер (GRASP Controller): приймає запит, перевіряє форму, передає службі.</summary>
public class OrdersController
{
    private readonly OrderService service;
    public OrdersController(OrderService service) { this.service = service; }

    public string Submit(CheckoutForm f)
    {
        if (f.Phone.Length != 13 || !f.Phone.StartsWith("+380")) return "Виправте номер телефону";      // 3а
        if (!f.Email.Contains('@')) return "Виправте адресу пошти";
        var r = service.PlaceOrder(f.CartId, f.StoreId, new Recipient(f.Name, f.Phone, f.Email));
        if (r.OrderNumber is null) return "Бракує товару: " + Describe(r.Shortages);
        return "Перехід на " + r.PaymentPage;
    }
    public string BankCallback(string orderNumber, Payment p) => service.ConfirmPayment(orderNumber, p).ToString();
    private static string Describe(IReadOnlyList<Shortage> list)
    {
        string s = "";
        foreach (var x in list) s += $"{x.Sku} (є {x.Available}) ";
        return s.Trim();
    }
}
