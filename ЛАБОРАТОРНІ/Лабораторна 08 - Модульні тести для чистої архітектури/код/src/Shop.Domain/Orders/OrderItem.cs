using Shop.Domain.Common;

namespace Shop.Domain.Orders;

/// <summary>Рядок замовлення. Ціну зафіксовано в мить оформлення (ФВ-4.1).</summary>
public sealed record OrderItem
{
    public const int MaxQuantity = 99;

    public OrderItem(string sku, string name, Money price, int quantity)
    {
        if (price.Amount == 0)
            throw new DomainException("Ціна товару має бути більшою за нуль");          // ФВ-10.1
        if (quantity is < 1 or > MaxQuantity)
            throw new DomainException($"Кількість товару: від 1 до {MaxQuantity}");      // ФВ-3.1
        Sku = sku;
        Name = name;
        Price = price;
        Quantity = quantity;
    }

    public string Sku { get; }
    public string Name { get; }
    public Money Price { get; }
    public int Quantity { get; }

    public Money Subtotal() => Price * Quantity;
}
