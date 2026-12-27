namespace Orders.Bll;

public enum OrderState { Placed, Paid, Cancelled }
public enum PaymentOutcome { Accepted, Rejected, Duplicate, RefundNeeded }

public class OrderItem
{
    public OrderItem(string sku, string name, decimal price, int quantity)
    {
        if (quantity is < 1 or > 99) throw new ArgumentOutOfRangeException(nameof(quantity));   // ФВ-3
        Sku = sku; Name = name; Price = price; Quantity = quantity;
    }
    public string Sku { get; private set; }
    public string Name { get; private set; }
    public decimal Price { get; private set; }
    public int Quantity { get; private set; }
}

public class Payment
{
    public Payment(string operationId, decimal amount, bool approved)
    { OperationId = operationId; Amount = amount; Approved = approved; }
    public string OperationId { get; private set; }
    public decimal Amount { get; private set; }
    public bool Approved { get; private set; }
}

/// <summary>Замовлення з лекції 8, спрощене: рядки, оплати, стан.</summary>
public class Order
{
    private readonly List<OrderItem> items = [];
    private readonly List<Payment> payments = [];

    public Order(string number, int storeId, string phone, DateTimeOffset reservedUntil)
    { Number = number; StoreId = storeId; Phone = phone; ReservedUntil = reservedUntil; }

    public int Id { get; private set; }
    public string Number { get; private set; }
    public int StoreId { get; private set; }
    public string Phone { get; private set; }
    public DateTimeOffset ReservedUntil { get; private set; }
    public OrderState State { get; private set; } = OrderState.Placed;
    public IReadOnlyList<OrderItem> Items => items;
    public IReadOnlyList<Payment> Payments => payments;

    public void AddItem(OrderItem item)
    {
        if (items.Count == 50) throw new RuleViolationException("Не більше ніж 50 товарів");     // ФВ-3
        items.Add(item);
    }

    public decimal Total() => Discount.Apply(items.Sum(i => i.Price * i.Quantity));

    public PaymentOutcome RegisterPayment(Payment p)
    {
        if (payments.Any(old => old.OperationId == p.OperationId)) return PaymentOutcome.Duplicate;
        payments.Add(p);
        if (!p.Approved) return PaymentOutcome.Rejected;
        if (State != OrderState.Placed || p.Amount != Total()) return PaymentOutcome.RefundNeeded;
        State = OrderState.Paid;
        return PaymentOutcome.Accepted;
    }

    public void Cancel()
    {
        if (State != OrderState.Placed) throw new RuleViolationException($"Не можна скасувати замовлення у стані {State}");
        State = OrderState.Cancelled;
    }

    public void ChangePhone(string phone)
    {
        if (State == OrderState.Cancelled) throw new RuleViolationException("Замовлення скасовано");
        Phone = phone;
    }

    public bool Expire(DateTimeOffset now)
    {
        if (State != OrderState.Placed || now < ReservedUntil) return false;
        State = OrderState.Cancelled;
        return true;
    }
}

/// <summary>Порушено правило предметної області. API перетворює на 409.</summary>
public class RuleViolationException(string message) : Exception(message);

/// <summary>Немає такого замовлення або товару. API перетворює на 404.</summary>
public class NotFoundException(string what) : Exception($"Не знайдено: {what}");
