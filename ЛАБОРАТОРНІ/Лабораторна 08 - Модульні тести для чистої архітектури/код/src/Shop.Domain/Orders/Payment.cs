using Shop.Domain.Common;

namespace Shop.Domain.Orders;

/// <summary>Одна спроба оплати, успішна чи ні. Даних картки тут немає й бути не може (НФВ-3).</summary>
public sealed record Payment(string OperationId, Money Amount, bool Approved);
