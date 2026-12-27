using Shop.Domain.Common;
using Shop.Tests;

namespace Shop.Domain.Tests;

public class OrderItemTests
{
    [Theory]
    [InlineData(1)]
    [InlineData(99)]
    public void Constructor_QuantityOnBorder_IsAccepted(int quantity) =>
        Make.Item(quantity: quantity).Quantity.Should().Be(quantity);

    [Theory]
    [InlineData(-1)]
    [InlineData(0)]
    [InlineData(100)]
    public void Constructor_QuantityOutsideBorder_Throws(int quantity)
    {
        var act = () => Make.Item(quantity: quantity);

        act.Should().Throw<DomainException>().WithMessage("*від 1 до 99*");
    }

    [Fact]
    public void Constructor_ZeroPrice_Throws()
    {
        var act = () => Make.Item(price: 0);

        act.Should().Throw<DomainException>();
    }
}
