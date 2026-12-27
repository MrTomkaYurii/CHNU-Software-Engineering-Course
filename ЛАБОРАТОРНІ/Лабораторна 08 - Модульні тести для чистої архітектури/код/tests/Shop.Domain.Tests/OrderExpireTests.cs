using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Domain.Tests;

public class OrderExpireTests
{
    private static readonly TimeSpan OneTick = TimeSpan.FromTicks(1);

    [Fact]
    public void Expire_JustBeforeDeadline_KeepsOrder()
    {
        var order = Make.Placed();

        var expired = order.Expire(order.ReservedUntil - OneTick);

        expired.Should().BeFalse();
        order.State.Should().Be(OrderState.Placed);
    }

    [Fact]
    public void Expire_ExactlyAtDeadline_CancelsOrder()
    {
        var order = Make.Placed();

        var expired = order.Expire(order.ReservedUntil);

        expired.Should().BeTrue();
        order.State.Should().Be(OrderState.Cancelled);
    }

    [Fact]
    public void Expire_PaidOrder_ChangesNothing()
    {
        var order = Make.InState(OrderState.Paid);

        order.Expire(Make.Noon.AddDays(1)).Should().BeFalse();
        order.State.Should().Be(OrderState.Paid);
    }
}
