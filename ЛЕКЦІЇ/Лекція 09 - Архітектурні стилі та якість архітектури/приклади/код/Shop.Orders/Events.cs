namespace Shop.Orders;

/// <summary>Подія: факт, який уже стався. Id потрібен, щоб отримувач розпізнав повторне доставлення.</summary>
public abstract record OrderEvent(Guid Id, string OrderNumber, Recipient Recipient);

public record OrderPlaced(Guid Id, string OrderNumber, Recipient Recipient, decimal Total) : OrderEvent(Id, OrderNumber, Recipient);
public record OrderPaid(Guid Id, string OrderNumber, Recipient Recipient, string PickupCode) : OrderEvent(Id, OrderNumber, Recipient);
public record PaymentRejected(Guid Id, string OrderNumber, Recipient Recipient, DateTime ReservedUntil) : OrderEvent(Id, OrderNumber, Recipient);
public record RefundRequested(Guid Id, string OrderNumber, Recipient Recipient, string OperationId, decimal Amount) : OrderEvent(Id, OrderNumber, Recipient);
public record OrderCancelled(Guid Id, string OrderNumber, Recipient Recipient) : OrderEvent(Id, OrderNumber, Recipient);
