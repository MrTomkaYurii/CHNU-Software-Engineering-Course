namespace Patterns.Structural;

// ---------- Adapter: чужий інтерфейс перекладаємо на свій ----------
public record PaymentResult(bool Ok, string Reason);
public interface IPayments { PaymentResult Charge(string order, decimal hryvnias); }

/// <summary>Клієнт банку, який ми не можемо змінити: копійки, коди, латиниця.</summary>
public class BankSdk { public int DoTransaction(long kopecks, string reference) => kopecks <= 0 ? 12 : reference.Contains("BAD") ? 51 : 0; }

public class BankAdapter(BankSdk sdk) : IPayments
{
    public PaymentResult Charge(string order, decimal hryvnias) => sdk.DoTransaction((long)(hryvnias * 100), order) switch
    {
        0 => new(true, ""),
        51 => new(false, "Недостатньо коштів"),
        var code => new(false, $"Відмова банку, код {code}"),
    };
}

// ---------- Decorator: той самий інтерфейс, додаткова поведінка ----------
public class RetryPayments(IPayments inner, int attempts) : IPayments
{
    public PaymentResult Charge(string order, decimal hryvnias)
    {
        for (int i = 1; ; i++)
            try { return inner.Charge(order, hryvnias); }
            catch (TimeoutException) when (i < attempts) { }
    }
}
public class LoggedPayments(IPayments inner, List<string> log) : IPayments
{
    public PaymentResult Charge(string order, decimal hryvnias)
    {
        try
        {
            var r = inner.Charge(order, hryvnias);
            log.Add($"{order}: {hryvnias} {(r.Ok ? "сплачено" : r.Reason)}");
            return r;
        }
        catch (TimeoutException) { log.Add($"{order}: немає відповіді"); throw; }
    }
}

// ---------- Proxy: той самий інтерфейс, але керує доступом до справжнього ----------
public interface IPriceSource { decimal PriceOf(string sku); }
public class CachingPrices(IPriceSource real) : IPriceSource
{
    private readonly Dictionary<string, decimal> cache = [];
    public decimal PriceOf(string sku) => cache.TryGetValue(sku, out var p) ? p : cache[sku] = real.PriceOf(sku);
}

// ---------- Composite: гілка й листок мають спільний інтерфейс ----------
public interface INode { string Name { get; } int Count(); }
public record Item(string Name) : INode { public int Count() => 1; }
public record Category(string Name, params INode[] Children) : INode { public int Count() => Children.Sum(c => c.Count()); }

// ---------- Facade: один простий вхід до кількох класів ----------
public class Stock { public bool Reserve(string sku, int n) => n <= 5; }
public class Labels { public string Print(string order) => $"Етикетка {order}"; }
public class CourierBooking { public string Book(string order) => $"Кур'єр для {order}"; }
public class Shipping(Stock stock, Labels labels, CourierBooking courier)
{
    public string? Ship(string order, string sku, int n) => stock.Reserve(sku, n) ? $"{labels.Print(order)}; {courier.Book(order)}" : null;
}

// ---------- Bridge: дві незалежні осі змін ----------
public interface IOutput { string Table(string title, IEnumerable<string> rows); }
public class HtmlOutput : IOutput { public string Table(string title, IEnumerable<string> rows) => $"<h1>{title}</h1><ul>{string.Concat(rows.Select(r => $"<li>{r}</li>"))}</ul>"; }
public class TextOutput : IOutput { public string Table(string title, IEnumerable<string> rows) => title + "\n" + string.Join("\n", rows.Select(r => "- " + r)); }
public abstract class ShopReport(IOutput output) { protected IOutput Output => output; public abstract string Render(); }
public class StockReport(IOutput output, params string[] items) : ShopReport(output) { public override string Render() => Output.Table("Залишки", items); }

// ---------- Flyweight: спільний незмінний об'єкт замість тисяч однакових ----------
public class Icons
{
    public sealed record Icon(string Name, byte[] Pixels);
    private readonly Dictionary<string, Icon> shared = [];
    public Icon Get(string name) => shared.TryGetValue(name, out var i) ? i : shared[name] = new(name, new byte[4096]);
}
