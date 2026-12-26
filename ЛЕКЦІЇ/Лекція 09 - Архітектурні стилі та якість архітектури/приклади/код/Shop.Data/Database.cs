namespace Shop.Data;

using Shop.Orders;

/// <summary>Мініатюрна база в пам'яті: транзакції та перевірка версій, як у справжній СКБД з оптимістичним блокуванням.</summary>
public class Database : IDatabase
{
    internal readonly Lock Gate = new();
    internal readonly Dictionary<string, Order> Rows = [];
    internal readonly Dictionary<string, int> Free = [];
    internal readonly Dictionary<string, IReadOnlyList<OrderItem>> Reserved = [];
    internal readonly List<OutboxRow> Outbox = [];
    internal int LastNumber;

    /// <summary>Для демонстрації збою: викликається просто перед записом.</summary>
    public Action? BeforeCommit { get; set; }

    public void SetStock(string sku, int quantity) { lock (Gate) Free[sku] = quantity; }
    public int FreeStock(string sku) { lock (Gate) return Free.GetValueOrDefault(sku); }
    public int OrdersCount { get { lock (Gate) return Rows.Count; } }
    public int Waiting { get { lock (Gate) return Outbox.Count(r => !r.Sent); } }
    public IUnitOfWork Begin() => new Transaction(this);
}

internal class OutboxRow(OrderEvent body) { public OrderEvent Body { get; } = body; public bool Sent { get; set; } public int Attempts { get; set; } }

internal class Transaction(Database db) : IUnitOfWork, IOrderRepository, IStock, IOutbox
{
    private readonly List<Action> check = [], write = [];
    public IOrderRepository Orders => this;
    public IStock Stock => this;
    IOutbox IUnitOfWork.Outbox => this;

    public string NextNumber() => $"З-{Interlocked.Increment(ref db.LastNumber):0000}";
    public Order? Find(string number) { lock (db.Gate) return db.Rows.TryGetValue(number, out var o) ? Copy(o, o.Version) : null; }
    public IReadOnlyList<string> Expired(DateTime now) { lock (db.Gate) return [.. db.Rows.Values.Where(o => o.State == OrderState.Placed && o.ReservedUntil <= now).Select(o => o.Number)]; }

    public void Save(Order order)
    {
        check.Add(() => { if ((db.Rows.TryGetValue(order.Number, out var now) ? now.Version : 0) != order.Version) throw new ConcurrencyException(order.Number); });
        write.Add(() => db.Rows[order.Number] = Copy(order, order.Version + 1));
    }

    public IReadOnlyList<Shortage> TryReserve(string orderNumber, IReadOnlyList<OrderItem> items)
    {
        List<Shortage> Lack() => [.. items.Where(i => db.Free.GetValueOrDefault(i.Sku) < i.Quantity).Select(i => new Shortage(i.Sku, db.Free.GetValueOrDefault(i.Sku)))];
        lock (db.Gate) if (Lack() is { Count: > 0 } list) return list;
        check.Add(() => { if (Lack().Count > 0) throw new ConcurrencyException("залишок"); });
        write.Add(() => { foreach (var i in items) db.Free[i.Sku] -= i.Quantity; db.Reserved[orderNumber] = items; });
        return [];
    }

    public void Release(string orderNumber) => write.Add(() => { if (db.Reserved.Remove(orderNumber, out var items)) foreach (var i in items) db.Free[i.Sku] += i.Quantity; });
    public void Add(OrderEvent e) => write.Add(() => db.Outbox.Add(new OutboxRow(e)));

    public void Commit()
    {
        db.BeforeCommit?.Invoke();
        lock (db.Gate) { foreach (var c in check) c(); foreach (var w in write) w(); }
        check.Clear(); write.Clear();
    }
    public void Dispose() { check.Clear(); write.Clear(); }                            // незафіксоване зникає

    private static Order Copy(Order o, int version) => new(o.Number, o.StoreId, o.Recipient, o.ReservedUntil, o.Items, o.State, o.PickupCode, o.Payments, version);
}
