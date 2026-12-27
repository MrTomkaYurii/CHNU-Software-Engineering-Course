namespace Patterns.Behavioral;

// ---------- Strategy через делегат: коли алгоритм має один метод ----------
public class Pricing(Func<decimal, decimal> discount) { public decimal Total(decimal sum) => sum - discount(sum); }

// ---------- Observer: подія C# ----------
public class OrderEvents { public event Action<string>? Paid; public void Pay(string order) => Paid?.Invoke(order); }

// ---------- Mediator: учасники знають посередника, а не одне одного ----------
public class CheckoutForm
{
    public string Delivery { get; private set; } = "store";
    public bool AddressEnabled { get; private set; }
    public bool CashEnabled { get; private set; } = true;
    public void ChooseDelivery(string d) { Delivery = d; AddressEnabled = d != "store"; CashEnabled = d != "post"; }
}

// ---------- Command: дія як об'єкт, тому її можна скасувати ----------
public interface ICommand { void Do(); void Undo(); }
public class Cart { public Dictionary<string, int> Lines { get; } = []; }
public class SetQuantity(Cart cart, string sku, int quantity) : ICommand
{
    private int before;
    public void Do() { cart.Lines.TryGetValue(sku, out before); Put(quantity); }
    public void Undo() => Put(before);
    private void Put(int n) { if (n == 0) cart.Lines.Remove(sku); else cart.Lines[sku] = n; }
}
public class History
{
    private readonly Stack<ICommand> done = [], undone = [];
    public void Run(ICommand c) { c.Do(); done.Push(c); undone.Clear(); }
    public void Undo() { if (done.TryPop(out var c)) { c.Undo(); undone.Push(c); } }
    public void Redo() { if (undone.TryPop(out var c)) { c.Do(); done.Push(c); } }
}

// ---------- Chain of Responsibility: кожна ланка вирішує або передає далі ----------
public record Request(string Phone, int Items, decimal Sum);
public abstract class Check
{
    private Check? next;
    public Check Then(Check c) { next = c; return c; }
    public string? Run(Request r) => Problem(r) ?? next?.Run(r);
    protected abstract string? Problem(Request r);
}
public class NotEmpty : Check { protected override string? Problem(Request r) => r.Items == 0 ? "порожній кошик" : null; }
public class GoodPhone : Check { protected override string? Problem(Request r) => r.Phone.StartsWith("+380") ? null : "телефон"; }
public class Limit(decimal max) : Check { protected override string? Problem(Request r) => r.Sum > max ? "потрібне підтвердження менеджера" : null; }

// ---------- Iterator: у C# його пише компілятор ----------
public static class Pages
{
    public static IEnumerable<int[]> Of(int[] items, int size) { for (int i = 0; i < items.Length; i += size) yield return items[i..Math.Min(i + size, items.Length)]; }
}

// ---------- Memento: знімок стану, у який не можна зазирнути ----------
public class Draft
{
    public string Text { get; private set; } = "";
    public void Write(string t) => Text += t;
    public object Save() => new Snapshot(Text);
    public void Restore(object s) => Text = ((Snapshot)s).Text;
    private record Snapshot(string Text);
}

// ---------- Visitor: нова операція над сталим набором класів ----------
public interface IShape { T Accept<T>(IVisitor<T> v); }
public record Goods(decimal Price) : IShape { public T Accept<T>(IVisitor<T> v) => v.Visit(this); }
public record Service(decimal Hours) : IShape { public T Accept<T>(IVisitor<T> v) => v.Visit(this); }
public interface IVisitor<T> { T Visit(Goods g); T Visit(Service s); }
public class CostVisitor : IVisitor<decimal> { public decimal Visit(Goods g) => g.Price; public decimal Visit(Service s) => s.Hours * 300; }

// ---------- Interpreter: маленька мова умов «sum>1000 and items<5» ----------
public static class Rule
{
    public static bool Eval(string text, IReadOnlyDictionary<string, decimal> v) => text.Split(" and ").All(p =>
    {
        int i = p.IndexOfAny(['>', '<']); decimal a = v[p[..i].Trim()], b = decimal.Parse(p[(i + 1)..]);
        return p[i] == '>' ? a > b : a < b;
    });
}
