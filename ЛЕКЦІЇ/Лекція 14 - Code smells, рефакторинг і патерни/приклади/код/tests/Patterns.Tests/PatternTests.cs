using System.IO.Compression;
using System.Text;
using Microsoft.Extensions.DependencyInjection;
using Patterns.Behavioral;
using Patterns.Creational;
using Patterns.Solid;
using Patterns.Structural;

public class CreationalTests
{
    [Fact] public void FactoryMethod_SubclassChoosesProduct() { Assert.StartsWith("SMS", new SmsReminder().Remind("+380", "З-1")); Assert.StartsWith("Лист", new EmailReminder().Remind("a@b", "З-1")); }
    [Fact] public void AbstractFactory_KeepsFamilyTogether() { Assert.EndsWith("грн", new Checkout(new UkraineKit()).Total(100)); Assert.EndsWith("zł", new Checkout(new PolandKit()).Total(100)); }
    [Fact]
    public void Builder_ChecksTheWhole()
    {
        var r = new ReportBuilder("Продажі").Column("Товар").Column("Сума").Between(new(2026, 1, 1), new(2026, 1, 31)).TopRows(10).Build();
        Assert.Equal(2, r.Columns.Count);
        Assert.Throws<InvalidOperationException>(() => new ReportBuilder("Порожній").Build());
    }
    [Fact] public void Prototype_WithCopies() { var a = new Promo("TEA10", 0.10m, new(2026, 12, 31)); var b = a with { Rate = 0.15m }; Assert.Equal(0.10m, a.Rate); Assert.Equal("TEA10", b.Code); }
    [Fact] public void Singleton_IsOneAndThreadSafe() { var seen = new HashSet<int>(); Parallel.For(0, 1000, _ => { int n = OrderNumbers.Instance.Next(); lock (seen) seen.Add(n); }); Assert.Equal(1000, seen.Count); }
}

public class StructuralTests
{
    private class Flaky(int failures) : IPayments { public int Calls; public PaymentResult Charge(string o, decimal h) => ++Calls <= failures ? throw new TimeoutException() : new(true, ""); }
    private class SlowPrices : IPriceSource { public int Calls; public decimal PriceOf(string sku) { Calls++; return 200; } }

    [Fact] public void Adapter_TranslatesUnitsAndCodes() { var p = new BankAdapter(new()); Assert.True(p.Charge("З-1", 47.50m).Ok); Assert.Equal("Недостатньо коштів", p.Charge("BAD", 10).Reason); }
    [Fact]
    public void Decorator_OrderMatters()
    {
        var inside = new List<string>(); var outside = new List<string>();
        new RetryPayments(new LoggedPayments(new Flaky(2), inside), 3).Charge("З-1", 100);
        new LoggedPayments(new RetryPayments(new Flaky(2), 3), outside).Charge("З-1", 100);
        Assert.Equal(["З-1: немає відповіді", "З-1: немає відповіді", "З-1: 100 сплачено"], inside);
        Assert.Equal(["З-1: 100 сплачено"], outside);
        Assert.Throws<TimeoutException>(() => new RetryPayments(new Flaky(3), 3).Charge("З-1", 100));
    }
    [Fact] public void Decorator_InDotNetStreams() { var ms = new MemoryStream(); using (var w = new StreamWriter(new GZipStream(ms, CompressionLevel.Optimal), Encoding.UTF8)) w.Write(new string('а', 10_000)); TestContext.Current.TestOutputHelper!.WriteLine($"20 000 байтів тексту стиснуто до {ms.ToArray().Length}"); Assert.True(ms.ToArray().Length < 200); }
    [Fact] public void Proxy_AsksOnce() { var real = new SlowPrices(); var p = new CachingPrices(real); p.PriceOf("TEA"); p.PriceOf("TEA"); Assert.Equal(1, real.Calls); }
    [Fact] public void Composite_CountsTree() => Assert.Equal(3, new Category("Усе", new Item("Чай"), new Category("Посуд", new Item("Чашка"), new Item("Сервіз"))).Count());
    [Fact] public void Facade_HidesThreeClasses() { var s = new Shipping(new(), new(), new()); Assert.NotNull(s.Ship("З-1", "TEA", 1)); Assert.Null(s.Ship("З-1", "TEA", 9)); }
    [Fact] public void Bridge_TwoAxes() { Assert.Contains("<li>Чай", new StockReport(new HtmlOutput(), "Чай").Render()); Assert.Contains("- Чай", new StockReport(new TextOutput(), "Чай").Render()); }
    [Fact] public void Flyweight_SharesInstance() { var i = new Icons(); Assert.Same(i.Get("чай"), i.Get("чай")); }
}

public class BehavioralTests
{
    [Fact] public void Strategy_AsDelegate() => Assert.Equal(4750, new Pricing(s => s >= 5000 ? s * 0.05m : 0).Total(5000));
    [Fact] public void Observer_ManyListeners() { var e = new OrderEvents(); var log = new List<string>(); e.Paid += o => log.Add("лист " + o); e.Paid += o => log.Add("склад " + o); e.Pay("З-1"); Assert.Equal(["лист З-1", "склад З-1"], log); }
    [Fact]
    public void Observer_FirstFailureStopsOthers()
    {
        var e = new OrderEvents(); bool second = false; e.Paid += _ => throw new InvalidOperationException("пошта лежить"); e.Paid += _ => second = true;
        Assert.Throws<InvalidOperationException>(() => e.Pay("З-1")); Assert.False(second);
    }
    [Fact]
    public void Observer_ForgottenSubscriptionKeepsObjectAlive()
    {
        var e = new OrderEvents(); var weak = Subscribe(e, unsubscribe: false); var clean = Subscribe(e, unsubscribe: true);
        GC.Collect(); GC.WaitForPendingFinalizers(); GC.Collect();
        Assert.True(weak.IsAlive); Assert.False(clean.IsAlive); GC.KeepAlive(e);
    }
    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
    private static WeakReference Subscribe(OrderEvents e, bool unsubscribe) { var l = new Listener(); e.Paid += l.On; if (unsubscribe) e.Paid -= l.On; return new(l); }
    private class Listener { private readonly byte[] big = new byte[1000]; public void On(string o) => big[0]++; }

    [Fact] public void Mediator_KeepsFormConsistent() { var f = new CheckoutForm(); f.ChooseDelivery("post"); Assert.True(f.AddressEnabled); Assert.False(f.CashEnabled); }
    [Fact]
    public void Command_UndoRedo()
    {
        var cart = new Cart(); var h = new History(); h.Run(new SetQuantity(cart, "TEA", 2)); h.Run(new SetQuantity(cart, "TEA", 5));
        h.Undo(); Assert.Equal(2, cart.Lines["TEA"]); h.Undo(); Assert.Empty(cart.Lines); h.Redo(); Assert.Equal(2, cart.Lines["TEA"]);
    }
    [Fact]
    public void Chain_StopsAtFirstProblem()
    {
        var first = new NotEmpty(); first.Then(new GoodPhone()).Then(new Limit(50_000));
        Assert.Equal("порожній кошик", first.Run(new("050", 0, 0))); Assert.Equal("телефон", first.Run(new("050", 1, 0))); Assert.Null(first.Run(new("+380", 1, 100)));
    }
    [Fact] public void Iterator_IsLazy() { Assert.Equal([5], Pages.Of([1, 2, 3, 4, 5], 2).Last()); }
    [Fact] public void Memento_Restores() { var d = new Draft(); d.Write("Чай"); var s = d.Save(); d.Write(" і кава"); d.Restore(s); Assert.Equal("Чай", d.Text); }
    [Fact] public void Visitor_AddsOperation() => Assert.Equal(500, new IShape[] { new Goods(200), new Service(1) }.Sum(x => x.Accept(new CostVisitor())));
    [Fact] public void Interpreter_Evaluates() => Assert.True(Rule.Eval("sum>1000 and items<5", new Dictionary<string, decimal> { ["sum"] = 1500, ["items"] = 2 }));
}

public class SolidTests
{
    private readonly ITestOutputHelper output = TestContext.Current.TestOutputHelper!;
    private static int Stretch(Rectangle r) { r.Width = 5; r.Height = 4; return r.Area; }

    [Fact] public void Lsp_SquareBreaksPromise() { Assert.Equal(20, Stretch(new Rectangle())); Assert.Equal(16, Stretch(new Square())); }
    [Fact] public void Lsp_ArrayIsNotAFullList() { IList<int> list = new int[3]; var e = Assert.Throws<NotSupportedException>(() => list.Add(1)); output.WriteLine($"{e.GetType().Name}: {e.Message}; IsReadOnly = {list.IsReadOnly}"); }
    [Fact]
    public void Di_CaptiveDependency()
    {
        var s = new ServiceCollection().AddScoped<DbSession>().AddSingleton<PriceCache>();
        using var careless = s.BuildServiceProvider(); Guid a, b;
        using (var r1 = careless.CreateScope()) a = r1.ServiceProvider.GetRequiredService<PriceCache>().SessionId;
        using (var r2 = careless.CreateScope()) b = r2.ServiceProvider.GetRequiredService<PriceCache>().SessionId;
        Assert.Equal(a, b);
        var e = Assert.Throws<AggregateException>(() => s.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true, ValidateOnBuild = true }));
        output.WriteLine(e.InnerExceptions[0].InnerException?.Message ?? e.InnerExceptions[0].Message);
    }
    [Fact]
    public void Di_Lifetimes()
    {
        var p = new ServiceCollection().AddScoped<DbSession>().BuildServiceProvider();
        using var x = p.CreateScope(); using var y = p.CreateScope();
        Assert.Same(x.ServiceProvider.GetService<DbSession>(), x.ServiceProvider.GetService<DbSession>()); Assert.NotSame(x.ServiceProvider.GetService<DbSession>(), y.ServiceProvider.GetService<DbSession>());
    }
    [Fact] public void Locator_FailsAtRuntime() { var e = Assert.Throws<KeyNotFoundException>(() => new HiddenDependency().Hi()); output.WriteLine(e.Message); }
}
