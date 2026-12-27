using Shop.Domain.Catalog;
using Shop.Domain.Common;

namespace Shop.Domain.Tests;

public class StockItemTests
{
    [Theory]
    [InlineData(0, Availability.None)]
    [InlineData(1, Availability.Low)]
    [InlineData(2, Availability.Low)]
    [InlineData(3, Availability.Available)]
    public void AvailabilityOf_EachBorder_FollowsRequirement(
        int left, Availability expected) =>
        StockItem.AvailabilityOf(left).Should().Be(expected);              // ФВ-1.1

    [Fact]
    public void Reserve_LastPiece_LeavesZero()
    {
        var stock = new StockItem(1, "TEA-01", 5);

        stock.Reserve(5);

        stock.Left.Should().Be(0);
    }

    [Fact]
    public void Reserve_MoreThanLeft_ThrowsAndKeepsLeft()
    {
        var stock = new StockItem(1, "TEA-01", 5);

        var act = () => stock.Reserve(6);

        act.Should().Throw<DomainException>();
        stock.Left.Should().Be(5);
    }
}
