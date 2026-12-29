namespace Shop.Host;

using Shop.Data; using Shop.Notifications; using Shop.Orders; using Shop.Payments;

public class ManualClock : IClock { public DateTime Now { get; set; } = new(2026, 10, 5, 12, 0, 0); public void Skip(int seconds) => Now = Now.AddSeconds(seconds); }

/// <summary>Банк-партнер: чужа система, яку можна «вимкнути».</summary>
public class Bank : IBankApi
{
    public bool Down { get; set; }
    public int Calls { get; private set; }
    public List<string> Refunds { get; } = [];
    public string CreatePayment(string orderNumber, decimal amount) { Calls++; if (Down) throw new TimeoutException("Банк мовчить 10 с"); return $"https://bank.example/pay/{orderNumber}"; }
    public void Refund(string operationId, decimal amount) { if (Down) throw new TimeoutException("Банк мовчить 10 с"); Refunds.Add(operationId); }
}

public class MailServer : IMailServer
{
    public bool Down { get; set; }
    public List<string> Letters { get; } = [];
    public void Send(string address, string text) { if (Down) throw new IOException("Пошта недоступна"); Letters.Add(text); }
}

/// <summary>Корінь збирання: єдине місце, яке знає всі модулі й з'єднує порти з реалізаціями.</summary>
public class World
{
    public ManualClock Clock { get; } = new();
    public Database Db { get; } = new();
    public Bank Bank { get; } = new();
    public MailServer Mail { get; } = new();
    public CircuitBreaker Breaker { get; }
    public OrderService Service { get; }
    public OutboxRelay Relay { get; }

    public World()
    {
        Db.SetStock("A-101", 5); Db.SetStock("B-200", 5);
        Breaker = new CircuitBreaker(Clock, threshold: 3, pause: TimeSpan.FromSeconds(30));
        int code = 4100;
        Service = new OrderService(Db, new CardGateway(Bank, Breaker), Clock, () => (++code).ToString());
        Relay = new OutboxRelay(Db, [new MailHandler(Mail), new RefundHandler(Bank)]);
    }
    public static readonly Recipient Olena = new("Олена", "+380501112233", "olena@example.com");
    public static readonly IReadOnlyList<OrderItem> Goods = [new("A-101", "Чайник", 899m, 1), new("B-200", "Лампа", 650m, 2)];
    public string Place() => Service.PlaceOrder(7, Olena, Goods).OrderNumber!;
}
