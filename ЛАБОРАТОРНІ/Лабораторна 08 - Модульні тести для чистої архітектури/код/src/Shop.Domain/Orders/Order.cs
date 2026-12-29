using Shop.Domain.Common;

namespace Shop.Domain.Orders;

/// <summary>
/// Замовлення, корінь агрегату. Стан, рядки й оплати змінюються лише методами цього класу.
/// Передбачені сценарієм події повертають підсумок, помилки програми кидають виняток (лекція 8).
/// </summary>
public sealed class Order
{
    public const int MaxItems = 50;                                            // ФВ-3.1
    public const int MaxCodeAttempts = 3;                                      // ФВ-8.3
    public static readonly TimeSpan ReserveTime = TimeSpan.FromMinutes(30);    // ФВ-4.2

    private readonly List<OrderItem> items = [];
    private readonly List<Payment> payments = [];

    private Order() { }                                                        // для Entity Framework

    public string Number { get; private init; } = "";
    public int StoreId { get; private init; }
    public Recipient Recipient { get; private init; } = null!;
    public DateTimeOffset ReservedUntil { get; private init; }
    public OrderState State { get; private set; }
    public string? PaidOperationId { get; private set; }                       // якою операцією сплачено
    public PickupCode? PickupCode { get; private set; }
    public int WrongCodeAttempts { get; private set; }
    public DateTimeOffset? IssuedAt { get; private set; }
    public IReadOnlyList<OrderItem> Items => items;
    public IReadOnlyList<Payment> Payments => payments;

    /// <summary>ВВ-2, крок 4: ціни зафіксовано, строк резерву відраховано.</summary>
    public static Order Place(string number, int storeId, Recipient recipient,
                              IReadOnlyCollection<OrderItem> items, DateTimeOffset now)
    {
        if (items.Count is < 1 or > MaxItems)
            throw new DomainException($"У замовленні від 1 до {MaxItems} різних товарів");
        if (items.DistinctBy(i => i.Sku).Count() != items.Count)
            throw new DomainException("Один товар не може займати два рядки");

        var order = new Order
        {
            Number = number,
            StoreId = storeId,
            Recipient = recipient,
            ReservedUntil = now + ReserveTime,
            State = OrderState.Placed
        };
        order.items.AddRange(items);
        return order;
    }

    public Money Total() => items.Aggregate(Money.Zero, (sum, item) => sum + item.Subtotal());

    public bool CanBePaid(DateTimeOffset now) => State == OrderState.Placed && now < ReservedUntil;

    /// <summary>ВВ-3. Повідомлення шле банк, тому приймаємо будь-яке й відповідаємо підсумком.</summary>
    public PaymentOutcome RegisterPayment(Payment payment)
    {
        if (payments.Any(p => p.OperationId == payment.OperationId))
            return PaymentOutcome.Duplicate;                                   // 5ґ: банк повторив
        payments.Add(payment);
        if (!payment.Approved)
            return PaymentOutcome.Rejected;                                    // 5а: банк відмовив
        if (State != OrderState.Placed || payment.Amount != Total())
            return PaymentOutcome.RefundNeeded;                                // 5г, ФВ-5.4
        State = OrderState.Paid;
        PaidOperationId = payment.OperationId;
        return PaymentOutcome.Accepted;
    }

    /// <summary>Код дають один раз і лише оплаченому замовленню.</summary>
    public void AssignCode(PickupCode code)
    {
        if (State != OrderState.Paid || PickupCode is not null)
            throw new DomainException("Код видачі дають один раз, після оплати");
        PickupCode = code;
    }

    /// <summary>5б: 30 хвилин минуло, а оплати немає (ФВ-4.3).</summary>
    public bool Expire(DateTimeOffset now)
    {
        if (State != OrderState.Placed || now < ReservedUntil)
            return false;
        State = OrderState.Cancelled;
        return true;
    }

    /// <summary>Касир зібрав товар. Повторний виклик нічого не змінює.</summary>
    public void MarkReady()
    {
        if (State == OrderState.Ready)
            return;
        if (State != OrderState.Paid)
            throw new DomainException($"Зібрати можна лише оплачене замовлення, а це у стані {State}");
        State = OrderState.Ready;
    }

    /// <summary>ФВ-7: покупець скасовує до видачі, сплачені кошти повертаються.</summary>
    public CancelResult Cancel()
    {
        switch (State)
        {
            case OrderState.Issued or OrderState.Returned:
                return new CancelResult(CancelOutcome.Rejected);
            case OrderState.Cancelled:
                return new CancelResult(CancelOutcome.AlreadyCancelled);
            default:
                var paid = State is OrderState.Paid or OrderState.Ready;
                State = OrderState.Cancelled;
                return new CancelResult(CancelOutcome.Cancelled, paid ? AcceptedPayment() : null);
        }
    }

    /// <summary>ВВ-4, ФВ-8: видача за одноразовим кодом.</summary>
    public IssueOutcome Issue(int storeId, string code, DateTimeOffset now)
    {
        if (storeId != StoreId)
            return IssueOutcome.WrongStore;                                    // 1б
        if (State is OrderState.Issued or OrderState.Returned)
            return IssueOutcome.AlreadyIssued;                                 // 1в
        if (State != OrderState.Ready)
            return IssueOutcome.NotReady;                                      // 2а
        if (WrongCodeAttempts >= MaxCodeAttempts)
            return IssueOutcome.CodeLocked;                                    // ФВ-8.3
        if (PickupCode?.Value != code)
        {
            WrongCodeAttempts++;
            return IssueOutcome.WrongCode;                                     // 1а
        }
        State = OrderState.Issued;
        IssuedAt = now;
        return IssueOutcome.Issued;
    }

    private Payment AcceptedPayment() => payments.Single(p => p.OperationId == PaidOperationId);
}
