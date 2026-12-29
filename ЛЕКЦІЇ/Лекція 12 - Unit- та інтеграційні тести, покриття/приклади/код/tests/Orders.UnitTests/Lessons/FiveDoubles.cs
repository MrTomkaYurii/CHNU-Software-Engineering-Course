using NSubstitute;
using Orders.Bll;

namespace Orders.UnitTests.Lessons;

/// <summary>П'ять видів дублерів, написаних руками, і той самий тест на NSubstitute.</summary>
public class FiveDoubles
{
    private class DummyNotifier : INotifier                       // dummy: лише заповнює місце
    { public Task SendAsync(string phone, string text) => throw new InvalidOperationException("Не мали викликати"); }

    private class StubCatalog : ICatalog                          // stub: наперед відома відповідь
    { public Task<Product?> FindAsync(string sku) => Task.FromResult<Product?>(new(sku, "Чай", 200m)); }

    private class SpyBank : IPaymentGateway                       // spy: записує, що з ним робили
    {
        public List<(string Number, decimal Amount)> Calls { get; } = [];
        public Task<string> StartAsync(string n, decimal a) { Calls.Add((n, a)); return Task.FromResult("page"); }
        public Task RefundAsync(string id, decimal a) => Task.CompletedTask;
    }

    private class FakeStock(int available) : IStock                // fake: працює насправді, але просто
    {
        public int Available { get; private set; } = available;
        public Task<IReadOnlyList<Shortage>> TryReserveAsync(IReadOnlyList<Line> lines)
        {
            int need = lines.Sum(l => l.Quantity);
            if (need > Available) return Task.FromResult<IReadOnlyList<Shortage>>([new("TEA", Available)]);
            Available -= need;
            return Task.FromResult<IReadOnlyList<Shortage>>([]);
        }
        public Task ReleaseAsync(IReadOnlyList<Line> lines) { Available += lines.Sum(l => l.Quantity); return Task.CompletedTask; }
    }

    [Fact]
    public async Task HandMade()
    {
        var bank = new SpyBank();
        var stock = new FakeStock(3);
        var numbers = Substitute.For<INumbers>();
        numbers.Next().Returns("A-1");
        var service = new OrderService(new StubCatalog(), stock, Substitute.For<IOrderRepository>(), bank,
                                       new DummyNotifier(), numbers, new NewOrderValidator(), TimeProvider.System);
        var order = new NewOrder(1, "+380501234567", [new Line("TEA", 2)]);

        await service.PlaceAsync(order);
        var second = await service.PlaceAsync(order);

        Assert.Equal(1, stock.Available);
        Assert.Single(second.Shortages);
        Assert.Equal(("A-1", 400m), Assert.Single(bank.Calls));
    }

    [Fact]
    public async Task WithNSubstitute()                           // mock: сам перевіряє виклик
    {
        var catalog = Substitute.For<ICatalog>();
        catalog.FindAsync("TEA").Returns(new Product("TEA", "Чай", 200m));
        var stock = Substitute.For<IStock>();
        stock.TryReserveAsync(default!).ReturnsForAnyArgs([]);
        var bank = Substitute.For<IPaymentGateway>();
        var numbers = Substitute.For<INumbers>();
        numbers.Next().Returns("A-1");
        var service = new OrderService(catalog, stock, Substitute.For<IOrderRepository>(), bank,
                                       Substitute.For<INotifier>(), numbers, new NewOrderValidator(), TimeProvider.System);

        await service.PlaceAsync(new(1, "+380501234567", [new Line("TEA", 2)]));

        await bank.Received(1).StartAsync("A-1", 400m);
    }
}
