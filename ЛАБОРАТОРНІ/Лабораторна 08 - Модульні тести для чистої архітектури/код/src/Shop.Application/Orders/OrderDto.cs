using Shop.Domain.Orders;

namespace Shop.Application.Orders;

public sealed record OrderItemDto(string Sku, string Name, decimal Price, int Quantity, decimal Subtotal);

/// <summary>Те, що бачить клієнт. Телефону, пошти й оплат тут немає навмисно.</summary>
public sealed record OrderDto(
    string Number, int StoreId, string State, string RecipientName, decimal Total,
    DateTimeOffset ReservedUntil, string? PickupCode, IReadOnlyList<OrderItemDto> Items);

/// <summary>Відображення сутності на DTO: звичайний метод замість бібліотеки.</summary>
public static class OrderMapping
{
    public static OrderDto ToDto(this Order order) => new(
        order.Number,
        order.StoreId,
        order.State.ToString(),
        order.Recipient.Name,
        order.Total().Amount,
        order.ReservedUntil,
        order.PickupCode?.Value,
        [.. order.Items.Select(i =>
            new OrderItemDto(i.Sku, i.Name, i.Price.Amount, i.Quantity, i.Subtotal().Amount))]);
}
