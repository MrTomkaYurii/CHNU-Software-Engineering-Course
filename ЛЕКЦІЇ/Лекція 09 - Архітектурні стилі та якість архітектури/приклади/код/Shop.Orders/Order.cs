namespace Shop.Orders;

public enum OrderState { Placed, Paid, Ready, Issued, Cancelled, Returned }
public enum PaymentOutcome { Accepted, Rejected, Duplicate, RefundNeeded }

public record Recipient(string Name, string Phone, string Email);
public record Payment(string OperationId, decimal Amount, bool Approved);
public record OrderItem(string Sku, string Name, decimal Price, int Quantity);

/// <summary>Замовлення з лекції 8. Додалося одне поле: Version, номер версії рядка в базі.</summary>
public class Order
{
    private readonly List<OrderItem> items;
    private readonly List<Payment> payments;

    public Order(string number, int storeId, Recipient recipient, DateTime reservedUntil, IEnumerable<OrderItem> items,
                 OrderState state = OrderState.Placed, string? pickupCode = null, IEnumerable<Payment>? payments = null, int version = 0)
    {
        Number = number; StoreId = storeId; Recipient = recipient; ReservedUntil = reservedUntil; State = state;
        PickupCode = pickupCode; Version = version; this.items = [.. items]; this.payments = [.. payments ?? []];
    }

    public string Number { get; }
    public int StoreId { get; }
    public Recipient Recipient { get; }
    public DateTime ReservedUntil { get; }
    public OrderState State { get; private set; }
    public string? PickupCode { get; private set; }
    public int Version { get; }
    public IReadOnlyList<OrderItem> Items => items;
    public IReadOnlyList<Payment> Payments => payments;

    public decimal Total() => items.Sum(i => i.Price * i.Quantity);
    public bool CanBePaid(DateTime now) => State == OrderState.Placed && now < ReservedUntil;

    public PaymentOutcome RegisterPayment(Payment p, Func<string> newCode)
    {
        if (payments.Any(old => old.OperationId == p.OperationId)) return PaymentOutcome.Duplicate;
        payments.Add(p);
        if (!p.Approved) return PaymentOutcome.Rejected;
        if (State != OrderState.Placed || p.Amount != Total()) return PaymentOutcome.RefundNeeded;
        State = OrderState.Paid; PickupCode = newCode();
        return PaymentOutcome.Accepted;
    }

    public bool Expire(DateTime now)
    {
        if (State != OrderState.Placed || now < ReservedUntil) return false;
        State = OrderState.Cancelled;
        return true;
    }
}
