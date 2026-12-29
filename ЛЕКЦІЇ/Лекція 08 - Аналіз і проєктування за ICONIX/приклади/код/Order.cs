namespace Shop;

public enum OrderState { Placed, Paid, Ready, Issued, Cancelled, Returned }
public enum PaymentOutcome { Accepted, Rejected, Duplicate, RefundNeeded }

public record Recipient(string Name, string Phone, string Email);
public record Payment(string OperationId, decimal Amount, bool Approved, DateTime At);

/// <summary>Рядок замовлення: ціну зафіксовано в мить оформлення (ФВ-4.1).</summary>
public class OrderItem
{
    public OrderItem(string sku, string name, decimal price, int quantity)
    {
        if (quantity is < 1 or > 99) throw new ArgumentOutOfRangeException(nameof(quantity));   // ФВ-3.1
        Sku = sku; Name = name; Price = price; Quantity = quantity;
    }
    public string Sku { get; }
    public string Name { get; }
    public decimal Price { get; }
    public int Quantity { get; }
    public decimal Subtotal() => Price * Quantity;
}

/// <summary>Замовлення: рядки, оплати, стан. Правила лежать поруч із даними.</summary>
public class Order
{
    private readonly List<OrderItem> items = [];
    private readonly List<Payment> payments = [];

    public Order(string number, string cartId, int storeId, Recipient recipient, DateTime reservedUntil)
    { Number = number; CartId = cartId; StoreId = storeId; Recipient = recipient; ReservedUntil = reservedUntil; }

    public string Number { get; }
    public string CartId { get; }
    public int StoreId { get; }
    public Recipient Recipient { get; }
    public DateTime ReservedUntil { get; }
    public OrderState State { get; private set; } = OrderState.Placed;
    public string? PickupCode { get; private set; }
    public IReadOnlyList<OrderItem> Items => items;

    public void AddItem(OrderItem item)
    {
        if (items.Count == 50) throw new InvalidOperationException("Не більше ніж 50 товарів");  // ФВ-3.1
        items.Add(item);
    }

    public decimal Total()
    {
        decimal sum = 0;
        foreach (var i in items) sum += i.Subtotal();
        return sum;
    }

    public bool CanBePaid(DateTime now) => State == OrderState.Placed && now < ReservedUntil;

    public PaymentOutcome RegisterPayment(Payment p)
    {
        foreach (var old in payments) if (old.OperationId == p.OperationId) return PaymentOutcome.Duplicate;
        payments.Add(p);
        if (!p.Approved) return PaymentOutcome.Rejected;
        if (State != OrderState.Placed || p.Amount != Total()) return PaymentOutcome.RefundNeeded;  // ФВ-5.4
        State = OrderState.Paid;
        return PaymentOutcome.Accepted;
    }

    public void AssignCode(string code)
    {
        if (State != OrderState.Paid || PickupCode != null) throw new InvalidOperationException("Код дають один раз, після оплати");
        PickupCode = code;
    }

    public bool Expire(DateTime now)
    {
        if (State != OrderState.Placed || now < ReservedUntil) return false;
        State = OrderState.Cancelled;
        return true;
    }
}
