using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Domain.Tests;

public class OrderPlaceTests
{
    [Fact]
    public void Place_ValidItems_CreatesPlacedOrderWithReserve()
    {
        // Arrange
        OrderItem[] items =
            [Make.Item("TEA-01", 120.50m, 2), Make.Item("HON-01", 245.90m, 1)];

        // Act
        var order = Make.Placed(items);

        // Assert
        order.State.Should().Be(OrderState.Placed);
        order.Total().Should().Be(new Money(486.90m));
        order.ReservedUntil.Should().Be(Make.Noon.AddMinutes(30));
        order.PickupCode.Should().BeNull();
    }

    [Theory]
    [InlineData(1, true)]
    [InlineData(50, true)]
    [InlineData(51, false)]
    public void Place_ItemCountAroundLimit_FollowsRule(int count, bool allowed)
    {
        var items = Enumerable.Range(1, count)
            .Select(i => Make.Item($"SKU-{i}")).ToArray();

        var act = () => Make.Placed(items);

        if (allowed)
            act.Should().NotThrow();
        else
            act.Should().Throw<DomainException>();
    }

    [Fact]
    public void Place_NoItems_Throws()
    {
        var recipient = new Recipient("Олена", Make.Phone, "olena@example.com");

        var act = () => Order.Place("Z-0001", 1, recipient, [], Make.Noon);

        act.Should().Throw<DomainException>();
    }

    [Fact]
    public void Place_SameSkuTwice_Throws()
    {
        var act = () => Make.Placed(Make.Item("TEA-01"), Make.Item("TEA-01"));

        act.Should().Throw<DomainException>().WithMessage("*два рядки*");
    }
}
