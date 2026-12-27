using Microsoft.Extensions.Time.Testing;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Application.Orders;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Application.Tests;

public class CancelExpiredOrdersHandlerTests
{
    private readonly Mock<IOrderRepository> orders = new();
    private readonly Mock<IStock> stock = new();
    private readonly Mock<IUnitOfWork> unitOfWork = new();
    private readonly Mock<INotifier> notifier = new();
    private readonly FakeTimeProvider clock = new(Make.Noon);
    private readonly Order order = Make.Placed();
    private readonly CancelExpiredOrdersHandler sut;

    public CancelExpiredOrdersHandlerTests()
    {
        orders.Setup(o => o.ExpiredAsync(
                It.IsAny<DateTimeOffset>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(["Z-0001"]);
        orders.Setup(o => o.FindAsync("Z-0001", It.IsAny<CancellationToken>()))
            .ReturnsAsync(order);
        sut = new CancelExpiredOrdersHandler(
            orders.Object, stock.Object, unitOfWork.Object, notifier.Object, clock);
    }

    [Fact]
    public async Task Handle_ThirtyMinutesPassed_CancelsAndReleasesStock()
    {
        clock.Advance(TimeSpan.FromMinutes(30));  // не чекаємо пів години

        var count = await sut.Handle(
            new CancelExpiredOrdersCommand(), CancellationToken.None);

        count.Should().Be(1);
        order.State.Should().Be(OrderState.Cancelled);
        stock.Verify(
            s => s.ReleaseAsync("Z-0001", It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task Handle_PaidInTheLastMoment_LeavesOrderAlone()
    {
        order.RegisterPayment(Make.Approved());
        clock.Advance(TimeSpan.FromMinutes(30));

        var count = await sut.Handle(
            new CancelExpiredOrdersCommand(), CancellationToken.None);

        count.Should().Be(0);
        stock.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task Handle_AnotherServerWasFaster_SendsNoLetter()
    {
        clock.Advance(TimeSpan.FromMinutes(30));
        unitOfWork.Setup(u => u.SaveChangesAsync(It.IsAny<CancellationToken>()))
            .ThrowsAsync(new ConcurrencyException());

        var count = await sut.Handle(
            new CancelExpiredOrdersCommand(), CancellationToken.None);

        count.Should().Be(0);
        notifier.VerifyNoOtherCalls();
    }
}
