using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Domain.Tests;

public class OrderPaymentTests
{
    [Fact]
    public void RegisterPayment_ApprovedExactSum_MarksPaid()
    {
        var order = Make.Placed();

        var outcome = order.RegisterPayment(Make.Approved(amount: 200));

        outcome.Should().Be(PaymentOutcome.Accepted);
        order.State.Should().Be(OrderState.Paid);
    }

    [Fact]
    public void RegisterPayment_Declined_KeepsStateAndRecordsAttempt()
    {
        var order = Make.Placed();

        var outcome = order.RegisterPayment(Make.Declined());

        outcome.Should().Be(PaymentOutcome.Rejected);
        order.State.Should().Be(OrderState.Placed);
        order.Payments.Should().ContainSingle();
    }

    [Fact]
    public void RegisterPayment_SameOperationTwice_IsDuplicate()
    {
        var order = Make.Placed();
        order.RegisterPayment(Make.Approved("op-1"));

        var second = order.RegisterPayment(Make.Approved("op-1"));

        second.Should().Be(PaymentOutcome.Duplicate);
        order.State.Should().Be(OrderState.Paid);
        order.Payments.Should().ContainSingle();
    }

    [Theory]
    [InlineData(199.99)]
    [InlineData(200.01)]
    public void RegisterPayment_WrongSum_NeedsRefund(decimal amount)
    {
        var order = Make.Placed();

        var outcome = order.RegisterPayment(Make.Approved(amount: amount));

        outcome.Should().Be(PaymentOutcome.RefundNeeded);
        order.State.Should().Be(OrderState.Placed);
    }

    [Fact]
    public void AssignCode_BeforePayment_Throws()
    {
        var order = Make.Placed();

        var act = () => order.AssignCode(new PickupCode("0427"));

        act.Should().Throw<DomainException>();
        order.PickupCode.Should().BeNull();
    }
}
