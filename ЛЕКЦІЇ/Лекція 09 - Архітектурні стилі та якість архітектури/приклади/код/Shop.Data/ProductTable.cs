namespace Shop.Data;

using Shop.Catalog;

public class ProductTable : IProductSource
{
    private readonly List<Product> rows =
    [
        new("A-101", "Чайник електричний", 899m, "Кухня"), new("A-102", "Чайник заварний", 420m, "Кухня"), new("B-200", "Лампа настільна", 650m, "Світло"),
    ];
    public IReadOnlyList<Product> All() => rows;
}
