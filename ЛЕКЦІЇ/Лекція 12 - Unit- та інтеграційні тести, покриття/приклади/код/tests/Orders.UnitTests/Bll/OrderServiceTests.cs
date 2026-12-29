using FluentValidation;
using Microsoft.Extensions.Time.Testing;
using Moq;
using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class OrderServiceTests
{
    private readonly Mock<ICatalog> catalog = new();
    private readonly Mock<IStock> stock = new();
    private readonly Mock<IOrderRepository> orders = new();
    private readonly Mock<IPaymentGateway> bank = new();
    private readonly Mock<INotifier> notifier = new();
    private readonly FakeTimeProvider clock = new(OrderBuilder.Noon);
    private readonly OrderService service;
    private static readonly NewOrder TwoTeas = new(1, "+380501234567", [new Line("TEA", 2)]);

    public OrderServiceTests()                               // xUnit створює новий об'єкт для кожного тесту
    {
        catalog.Setup(c => c.FindAsync("TEA")).ReturnsAsync(new Product("TEA", "Чай", 200m));
        stock.Setup(s => s.TryReserveAsync(It.IsAny<IReadOnlyList<Line>>())).ReturnsAsync([]);
        bank.Setup(b => b.StartAsync(It.IsAny<string>(), It.IsAny<decimal>())).ReturnsAsync("https://bank/pay");
        var numbers = Mock.Of<INumbers>(n => n.Next() == "A-1");
        service = new OrderService(catalog.Object, stock.Object, orders.Object, bank.Object,
                                   notifier.Object, numbers, new NewOrderValidator(), clock);
    }

    [Fact]
    public async Task Place_GoodsAvailable_SavesOrderAndStartsPayment()
    {
        var result = await service.PlaceAsync(TwoTeas);

        Assert.Equal("A-1", result.Number);
        orders.Verify(r => r.AddAsync(It.Is<Order>(o => o.Total() == 400m
                                      && o.ReservedUntil == OrderBuilder.Noon.AddMinutes(30))), Times.Once);
        bank.Verify(b => b.StartAsync("A-1", 400m), Times.Once);
    }

    [Fact]
    public async Task Place_Shortage_NothingSavedAndBankNotCalled()
    {
        stock.Setup(s => s.TryReserveAsync(It.IsAny<IReadOnlyList<Line>>())).ReturnsAsync([new Shortage("TEA", 1)]);

        var result = await service.PlaceAsync(TwoTeas);

        Assert.Null(result.Number);
        Assert.Equal(new Shortage("TEA", 1), Assert.Single(result.Shortages));
        orders.Verify(r => r.AddAsync(It.IsAny<Order>()), Times.Never);
        bank.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task Place_UnknownProduct_Throws()
    {
        var order = TwoTeas with { Lines = [new Line("GHOST", 1)] };
        await Assert.ThrowsAsync<NotFoundException>(() => service.PlaceAsync(order));
        stock.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task Place_InvalidRequest_ThrowsBeforeAnyWork()
    {
        await Assert.ThrowsAsync<ValidationException>(() => service.PlaceAsync(TwoTeas with { Phone = "123" }));
        catalog.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task ConfirmPayment_Accepted_NotifiesBuyer()
    {
        orders.Setup(r => r.FindAsync("A-1")).ReturnsAsync(new OrderBuilder().Costing(200).Build());

        var outcome = await service.ConfirmPaymentAsync("A-1", new Payment("op-1", 200, true));

        Assert.Equal(PaymentOutcome.Accepted, outcome);
        orders.Verify(r => r.SaveAsync(), Times.Once);
        notifier.Verify(n => n.SendAsync("+380501234567", It.Is<string>(t => t.Contains("A-1"))), Times.Once);
    }

    [Fact]
    public async Task ConfirmPayment_LateMoney_IsRefunded()
    {
        var order = new OrderBuilder().Costing(200).Build();
        order.Cancel();
        orders.Setup(r => r.FindAsync("A-1")).ReturnsAsync(order);

        await service.ConfirmPaymentAsync("A-1", new Payment("op-1", 200, true));

        bank.Verify(b => b.RefundAsync("op-1", 200m), Times.Once);
        notifier.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task Cancel_SavesStateAndReturnsGoods()
    {
        var order = new OrderBuilder().Quantity(3).Build();
        orders.Setup(r => r.FindAsync("A-1")).ReturnsAsync(order);

        await service.CancelAsync("A-1");

        Assert.Equal(OrderState.Cancelled, order.State);
        orders.Verify(r => r.SaveAsync(), Times.Once);
        stock.Verify(s => s.ReleaseAsync(It.Is<IReadOnlyList<Line>>(l => l.Single() == new Line("TEA", 3))), Times.Once);
    }

    [Fact]
    public async Task Cancel_UnknownOrder_Throws() =>
        await Assert.ThrowsAsync<NotFoundException>(() => service.CancelAsync("NOPE"));

    [Fact]
    public async Task CancelExpired_AfterHalfAnHour_CancelsAndReleases()
    {
        var order = new OrderBuilder().Build();
        orders.Setup(r => r.OverdueAsync(It.IsAny<DateTimeOffset>())).ReturnsAsync([order]);

        clock.Advance(TimeSpan.FromMinutes(29));
        Assert.Equal(0, await service.CancelExpiredAsync());
        clock.Advance(TimeSpan.FromMinutes(1));              // тридцять хвилин минають миттєво
        Assert.Equal(1, await service.CancelExpiredAsync());

        Assert.Equal(OrderState.Cancelled, order.State);
        orders.Verify(r => r.SaveAsync(), Times.Once);
        stock.Verify(s => s.ReleaseAsync(It.IsAny<IReadOnlyList<Line>>()), Times.Once);
    }
}
