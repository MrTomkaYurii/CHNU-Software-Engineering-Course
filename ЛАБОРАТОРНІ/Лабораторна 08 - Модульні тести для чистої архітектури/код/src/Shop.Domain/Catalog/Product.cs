using Shop.Domain.Common;

namespace Shop.Domain.Catalog;

/// <summary>Запис історії цін (ФВ-10.2): попередня ціна, час, менеджер.</summary>
public sealed record PriceChange(Money OldPrice, DateTimeOffset ChangedAt, string Manager);

public sealed class Product
{
    private readonly List<PriceChange> priceHistory = [];

    public Product(string sku, string name, Money price)
    {
        Sku = sku;
        Name = name;
        Price = RequirePositive(price);
    }

    public string Sku { get; }
    public string Name { get; }
    public Money Price { get; private set; }
    public IReadOnlyList<PriceChange> PriceHistory => priceHistory;

    /// <summary>Повертає false, якщо ціна та сама: у такому разі історія не росте.</summary>
    public bool ChangePrice(Money newPrice, string manager, DateTimeOffset now)
    {
        RequirePositive(newPrice);
        if (newPrice == Price)
            return false;
        priceHistory.Add(new PriceChange(Price, now, manager));
        Price = newPrice;
        return true;
    }

    private static Money RequirePositive(Money price) =>
        price.Amount > 0 ? price : throw new DomainException("Ціна товару має бути більшою за нуль");
}
