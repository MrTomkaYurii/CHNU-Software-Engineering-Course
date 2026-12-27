using Microsoft.Extensions.Time.Testing;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Application.Orders;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Application.Tests;

public class ConfirmPaymentHandlerTests
{
    private readonly Mock<IOrderRepository> orders = new();
    private readonly Mock<IPickupCodeSource> codeSource = new();
    private readonly Mock<IUnitOfWork> unitOfWork = new();
    private readonly Mock<IPaymentGateway> bank = new();
    private readonly Mock<INotifier> notifier = new();
    private readonly FakeTimeProvider clock = new(Make.Noon);
    private readonly ConfirmPaymentHandler sut;

    public ConfirmPaymentHandlerTests()
    {
        codeSource.Setup(c => c.NewCode()).Returns(new PickupCode("0427"));
        sut = new ConfirmPaymentHandler(orders.Object,
            new PickupCodes(codeSource.Object, orders.Object),     // справжній клас, не дублер
            unitOfWork.Object, bank.Object, notifier.Object, clock);
    }

    [Fact]
    public async Task Handle_Approved_AssignsCodeAndSendsIt()
    {
        var order = Stored(Make.Placed());

        var outcome = await sut.Handle(Paid(), CancellationToken.None);

        outcome.Should().Be(PaymentOutcome.Accepted);
        order.PickupCode.Should().Be(new PickupCode("0427"));
        notifier.Verify(n => n.SendAsync(order.Recipient,
            It.Is<string>(text => text.Contains("0427")), It.IsAny<CancellationToken>()), Times.Once);
        unitOfWork.Verify(u => u.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task Handle_PaymentAfterCancellation_RefundsMoney()
    {
        var order = Stored(Make.InState(OrderState.Cancelled));

        var outcome = await sut.Handle(Paid(), CancellationToken.None);

        outcome.Should().Be(PaymentOutcome.RefundNeeded);
        bank.Verify(b => b.RefundAsync("op-1", new Money(200), It.IsAny<CancellationToken>()),
            Times.Once);
        order.PickupCode.Should().BeNull();
    }

    [Fact]
    public async Task Handle_BankRepeatsMessage_DoesNothingTwice()
    {
        Stored(Make.InState(OrderState.Paid));                     // op-1 уже зараховано

        var outcome = await sut.Handle(Paid(), CancellationToken.None);

        outcome.Should().Be(PaymentOutcome.Duplicate);
        unitOfWork.VerifyNoOtherCalls();
        bank.VerifyNoOtherCalls();
        notifier.VerifyNoOtherCalls();
    }

    [Theory]
    [InlineData(29, 1)]                                            // резерв ще діє: лист є
    [InlineData(30, 0)]                                            // строк минув: листа немає
    public async Task Handle_Declined_WritesOnlyWhileReserved(int minutes, int letters)
    {
        Stored(Make.Placed());
        clock.Advance(TimeSpan.FromMinutes(minutes));

        await sut.Handle(Paid() with { Approved = false }, CancellationToken.None);

        notifier.Verify(n => n.SendAsync(It.IsAny<Recipient>(), It.IsAny<string>(),
            It.IsAny<CancellationToken>()), Times.Exactly(letters));
    }

    [Fact]
    public async Task Handle_FirstCodeIsTaken_TakesNextOne()
    {
        var order = Stored(Make.Placed());
        codeSource.SetupSequence(c => c.NewCode())
            .Returns(new PickupCode("1111"))
            .Returns(new PickupCode("2222"));
        orders.Setup(o => o.IsCodeInUseAsync(
                1, new PickupCode("1111"), It.IsAny<CancellationToken>()))
            .ReturnsAsync(true);

        await sut.Handle(Paid(), CancellationToken.None);

        order.PickupCode.Should().Be(new PickupCode("2222"));
    }

    [Fact]
    public async Task Handle_UnknownOrder_ThrowsNotFound()
    {
        var act = () => sut.Handle(Paid(), CancellationToken.None);

        await act.Should().ThrowAsync<NotFoundException>();
    }

    private static ConfirmPaymentCommand Paid() => new("Z-0001", "op-1", 200, Approved: true);

    private Order Stored(Order order)
    {
        orders.Setup(o => o.FindAsync("Z-0001", It.IsAny<CancellationToken>()))
            .ReturnsAsync(order);
        return order;
    }
}
