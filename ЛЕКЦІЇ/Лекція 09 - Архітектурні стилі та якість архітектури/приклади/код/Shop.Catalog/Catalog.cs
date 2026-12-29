namespace Shop.Catalog;

public record Product(string Sku, string Name, decimal Price, string Category);
public record StockLine(string Sku, int Quantity);

public interface IProductSource { IReadOnlyList<Product> All(); }

public class CatalogSearch(IProductSource source)
{
    public IReadOnlyList<Product> Find(string text) => [.. source.All().Where(p => p.Name.Contains(text, StringComparison.CurrentCultureIgnoreCase)).OrderBy(p => p.Price)];
    public Product? BySku(string sku) => source.All().FirstOrDefault(p => p.Sku == sku);
}

/// <summary>Розбирає файл залишків касової системи (О-2). Хибні рядки не зупиняють решту.</summary>
public class StockImport
{
    public IReadOnlyList<string> Errors => errors;
    private readonly List<string> errors = [];
    public IReadOnlyList<StockLine> Parse(IEnumerable<string> lines)
    {
        var result = new List<StockLine>();
        foreach (var line in lines)
        {
            var p = line.Split(';');
            if (p.Length == 2 && int.TryParse(p[1], out int q) && q >= 0) result.Add(new StockLine(p[0], q)); else errors.Add(line);
        }
        return result;
    }
}
