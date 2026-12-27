namespace Step05Mistake;

/// <summary>Усе, чим один спосіб доставки відрізняється від іншого, зібрано в одному місці.</summary>
public interface IDelivery
{
    bool NeedsAddress { get; }
    bool CanSendUnpaid { get; }
    decimal CostFor(Order o);
    string Promise(Address a);
    string Dispatched { get; }
    string WaybillLine(Address a);
}

public class StorePickup : IDelivery
{
    public bool NeedsAddress => false;
    public bool CanSendUnpaid => true;
    public decimal CostFor(Order o) => 0;
    public string Promise(Address a) => "чекає в магазині";
    public string Dispatched => "можна забрати";
    public string WaybillLine(Address a) => "видати в магазині";
}

public class Courier : IDelivery
{
    private const decimal Cost = 120m, FreeFrom = 2_000m;
    public bool NeedsAddress => true;
    public bool CanSendUnpaid => false;
    public decimal CostFor(Order o) => o.ToPayForGoods >= FreeFrom ? 0 : Cost;
    public string Promise(Address a) => "кур'єр, " + a;
    public string Dispatched => "у дорозі";
    public string WaybillLine(Address a) => "кур'єр: " + a;
}

public class Post : IDelivery
{
    private const decimal Base = 70m, FreeWeight = 2m, PerKg = 10m;
    public bool NeedsAddress => true;
    public bool CanSendUnpaid => false;
    public decimal CostFor(Order o) => Base + Math.Max(0, Math.Ceiling(o.Weight - FreeWeight)) * PerKg;
    public string Promise(Address a) => "пошта, " + a;
    public string Dispatched => "у дорозі";
    public string WaybillLine(Address a) => "пошта: " + a;
}

/// <summary>Єдине місце, де назва з форми перетворюється на об'єкт.</summary>
public static class Deliveries
{
    private static readonly Dictionary<string, IDelivery> all = new() { ["store"] = new StorePickup(), ["courier"] = new Courier(), ["post"] = new Post() };
    public static IDelivery? Find(string code) => all.GetValueOrDefault(code);
}
