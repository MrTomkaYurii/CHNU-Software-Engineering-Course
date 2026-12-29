using Shop.Domain.Common;

namespace Shop.Domain.Catalog;

public enum Availability { None, Low, Available }

/// <summary>Залишок товару в магазині без урахування резерву (глосарій лекції 5).</summary>
public sealed class StockItem(int storeId, string sku, int left)
{
    public int StoreId { get; } = storeId;
    public string Sku { get; } = sku;
    public int Left { get; private set; } =
        left >= 0 ? left : throw new DomainException("Залишок не може бути від'ємним");

    /// <summary>ФВ-1.1: «є» від 3, «закінчується» 1–2, «немає» 0.</summary>
    public static Availability AvailabilityOf(int left) => left switch
    {
        >= 3 => Availability.Available,
        >= 1 => Availability.Low,
        _ => Availability.None
    };

    public void Reserve(int quantity)
    {
        if (quantity < 1)
            throw new DomainException("Резервують щонайменше один примірник");
        if (quantity > Left)
            throw new DomainException($"{Sku}: є {Left}, потрібно {quantity}");
        Left -= quantity;
    }

    public void Release(int quantity)
    {
        if (quantity < 1)
            throw new DomainException("Повертають щонайменше один примірник");
        Left += quantity;
    }
}
