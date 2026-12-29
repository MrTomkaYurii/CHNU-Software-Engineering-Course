namespace Shop.Orders;

public record PlaceResult(string? OrderNumber, string? PaymentPage, IReadOnlyList<Shortage> Shortages);

/// <summary>Варіанти ВВ-2 і ВВ-3. Кожна зміна стану йде однією транзакцією разом із подією про неї.</summary>
public class OrderService(IDatabase db, IPaymentGateway bank, IClock clock, Func<string> newCode)
{
    public PlaceResult PlaceOrder(int storeId, Recipient recipient, IReadOnlyList<OrderItem> items)
    {
        Order order;
        using (var tx = db.Begin())
        {
            order = new Order(tx.Orders.NextNumber(), storeId, recipient, clock.Now.AddMinutes(30), items);
            var shortages = tx.Stock.TryReserve(order.Number, items);
            if (shortages.Count > 0) return new PlaceResult(null, null, shortages);   // без Commit: резерву немає
            tx.Orders.Save(order);
            tx.Outbox.Add(new OrderPlaced(Guid.NewGuid(), order.Number, recipient, order.Total()));
            tx.Commit();
        }
        return new PlaceResult(order.Number, TryStart(order), []);                     // банк уже поза транзакцією
    }

    public PaymentOutcome ConfirmPayment(string number, Payment payment)
    {
        using var tx = db.Begin();
        var order = tx.Orders.Find(number) ?? throw new KeyNotFoundException(number);
        var outcome = order.RegisterPayment(payment, newCode);
        if (outcome == PaymentOutcome.Duplicate) return outcome;
        tx.Orders.Save(order);
        if (outcome == PaymentOutcome.Accepted) tx.Outbox.Add(new OrderPaid(Guid.NewGuid(), number, order.Recipient, order.PickupCode!));
        else if (outcome == PaymentOutcome.RefundNeeded) tx.Outbox.Add(new RefundRequested(Guid.NewGuid(), number, order.Recipient, payment.OperationId, payment.Amount));
        else if (order.CanBePaid(clock.Now)) tx.Outbox.Add(new PaymentRejected(Guid.NewGuid(), number, order.Recipient, order.ReservedUntil));
        tx.Commit();
        return outcome;
    }

    /// <summary>Фонове завдання. Може працювати на кількох серверах одночасно.</summary>
    public int CancelExpired()
    {
        IReadOnlyList<string> numbers;
        using (var read = db.Begin()) numbers = read.Orders.Expired(clock.Now);
        return numbers.Count(CancelOne);
    }

    private bool CancelOne(string number)
    {
        try
        {
            using var tx = db.Begin();
            var order = tx.Orders.Find(number)!;
            if (!order.Expire(clock.Now)) return false;
            tx.Orders.Save(order);
            tx.Stock.Release(number);
            tx.Outbox.Add(new OrderCancelled(Guid.NewGuid(), number, order.Recipient));
            tx.Commit();
            return true;
        }
        catch (ConcurrencyException) { return false; }                                // інший сервер устиг раніше
    }

    private string? TryStart(Order order)
    {
        try { return bank.Start(order.Number, order.Total()); }
        catch (Exception e) when (e is TimeoutException or InvalidOperationException) { return null; }  // оплатять пізніше
    }
}
