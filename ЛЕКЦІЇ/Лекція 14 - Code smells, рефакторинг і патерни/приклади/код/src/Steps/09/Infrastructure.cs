namespace Step09;

public interface IOrderStore { void Add(Order o); Order Get(string number); string NextNumber(); }

public class MemoryStore : IOrderStore
{
    private readonly Dictionary<string, Order> orders = [];
    public void Add(Order o) => orders[o.Number] = o;
    public Order Get(string number) => orders[number];
    public string NextNumber() => "З-" + (orders.Count + 1);
}

public interface INotifier { void Notify(Order o, string text); }

public class Outbox : INotifier
{
    public List<string> Messages { get; } = [];
    public void Notify(Order o, string text) => Messages.Add(o.Customer.Phone + ": " + o.Customer.Name + ", замовлення " + o.Number + " " + text);
}
