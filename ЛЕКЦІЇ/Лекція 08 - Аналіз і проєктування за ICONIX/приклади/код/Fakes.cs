namespace Demo;

using System.Reflection;
using Shop;

/// <summary>Підставні зовнішні системи: працюють у пам'яті, без бази, банку й пошти.</summary>
public class MemoryCarts : ICartStore
{
    public Dictionary<string, List<CartLine>> Data = [];
    public IReadOnlyList<CartLine> Lines(string id) => Data.TryGetValue(id, out var l) ? l : [];
    public void Clear(string id) => Data.Remove(id);
}
public class MemoryStock : IStock
{
    public Dictionary<(int Store, string Sku), int> Free = [];
    private readonly Dictionary<string, List<((int, string) Key, int N)>> reserved = [];
    public IReadOnlyList<Shortage> TryReserve(string number, int store, IReadOnlyList<CartLine> lines, DateTime until)
    {
        var bad = lines.Where(l => Left(store, l.Sku) < l.Quantity).Select(l => new Shortage(l.Sku, Left(store, l.Sku))).ToList();
        if (bad.Count > 0) return bad;
        foreach (var l in lines) Free[(store, l.Sku)] -= l.Quantity;
        reserved[number] = [.. lines.Select(l => ((store, l.Sku), l.Quantity))];
        return bad;
    }
    public void Release(string number) { if (reserved.Remove(number, out var r)) foreach (var (k, n) in r) Free[k] += n; }
    public int Left(int store, string sku) => Free.GetValueOrDefault((store, sku));
}
public class MemoryOrders : IOrderRepository
{
    private readonly Dictionary<string, Order> data = [];
    private int last = 1040;
    public string NextNumber() => $"З-{++last}";
    public void Save(Order o) => data[o.Number] = o;
    public Order? Find(string n) => data.GetValueOrDefault(n);
    public IReadOnlyList<Order> Unpaid() => [.. data.Values.Where(o => o.State == OrderState.Placed)];
    public bool IsCodeInUse(int store, string code) => data.Values.Any(o => o.StoreId == store && o.PickupCode == code && (o.State == OrderState.Paid || o.State == OrderState.Ready));
}
public class FakeBank : IPaymentGateway
{
    public List<(string Number, decimal Amount)> Started = [];
    public List<string> Refunds = [];
    public string Start(string number, decimal amount) { Started.Add((number, amount)); return $"https://bank.example/pay/{number}"; }
    public void Refund(string op, decimal amount) => Refunds.Add(op);
}
public class Outbox : INotifier { public List<string> Sent = []; public void Send(Recipient to, string text) => Sent.Add(text); }
public class ManualClock : IClock { public DateTime Now { get; set; } = new(2026, 10, 5, 12, 0, 0); }
public class CodeList(params string[] codes) : ICodeSource { private int i; public string NewCode() => codes[Math.Min(i++, codes.Length - 1)]; }

/// <summary>Обгортка, що друкує кожен виклик через інтерфейс: виходить текстова діаграма послідовності.</summary>
public class Trace<T> : DispatchProxy where T : class
{
    private T target = null!;
    public static T Wrap(T t) { var p = Create<T, Trace<T>>(); ((Trace<T>)(object)p).target = t; return p; }
    protected override object? Invoke(MethodInfo? m, object?[]? args)
    {
        var r = m!.Invoke(target, args);
        if (typeof(T) != typeof(IClock)) World.Log($"  :OrderService -> :{typeof(T).Name,-17} {m.Name}({string.Join(", ", (args ?? []).Select(World.Show))})" + (m.ReturnType == typeof(void) ? "" : $"  => {World.Show(r)}"));
        return r;
    }
}

public class World
{
    public static bool Loud;
    public static void Log(string s) { if (Loud) Console.WriteLine(s); }
    public static string Show(object? x) => x switch
    {
        null => "null", string s => s, decimal d => d.ToString("0.##"), DateTime t => t.ToString("HH:mm"), Recipient r => r.Name, Order o => $"{o.Number}:{o.State}",
        IReadOnlyList<CartLine> l => $"{l.Count} рядки", IReadOnlyList<Shortage> l => l.Count == 0 ? "вистачає" : "бракує: " + string.Join("; ", l.Select(s => $"{s.Sku}, є {s.Available}")), IReadOnlyList<Order> l => $"{l.Count} замовлення", _ => x.ToString() ?? ""
    };
    public MemoryCarts Carts = new(); public MemoryStock Stock = new(); public MemoryOrders Orders = new(); public FakeBank Bank = new(); public Outbox Mail = new(); public ManualClock Clock = new();
    public OrderService Service; public OrdersController Controller;
    public static readonly Recipient Olena = new("Олена", "+380501112233", "olena@example.com");
    public World(params string[] codes)
    {
        Carts.Data["к1"] = [new("ЧАЙ-01", "Чай", 120.50m, 2), new("КАВА-07", "Кава", 310m, 1)];
        Stock.Free[(3, "ЧАЙ-01")] = 5; Stock.Free[(3, "КАВА-07")] = 1;
        var orders = Trace<IOrderRepository>.Wrap(Orders);
        Service = new(Trace<ICartStore>.Wrap(Carts), Trace<IStock>.Wrap(Stock), orders, Trace<IPaymentGateway>.Wrap(Bank), Trace<INotifier>.Wrap(Mail), new PickupCodes(new CodeList(codes.Length > 0 ? codes : ["4821"]), orders), Clock);
        Controller = new(Service);
    }
    public PlaceResult Place() => Service.PlaceOrder("к1", 3, Olena);
    public Payment Pay(string op, bool ok, decimal amount = 551m) => new(op, amount, ok, Clock.Now);
}
