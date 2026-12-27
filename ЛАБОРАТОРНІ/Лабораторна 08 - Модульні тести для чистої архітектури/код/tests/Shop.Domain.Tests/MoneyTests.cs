using System.Globalization;
using Shop.Domain.Common;

namespace Shop.Domain.Tests;

public class MoneyTests
{
    [Fact]
    public void Constructor_NegativeAmount_Throws()
    {
        // Act
        var act = () => new Money(-0.01m);

        // Assert
        act.Should().Throw<DomainException>();
    }

    [Theory]
    [InlineData("0")]
    [InlineData("0.01")]
    [InlineData("1.50")]
    public void Constructor_UpToTwoDecimals_KeepsAmount(string text)
    {
        var amount = decimal.Parse(text, CultureInfo.InvariantCulture);

        new Money(amount).Amount.Should().Be(amount);
    }

    [Fact]
    public void Constructor_ThreeDecimals_Throws()
    {
        var act = () => new Money(0.001m);

        act.Should().Throw<DomainException>();
    }

    [Fact]
    public void Equality_SameAmount_AreEqual() =>
        new Money(10).Should().Be(new Money(10.00m));

    [Fact]
    public void Operators_AddAndMultiply_CalculateExactly() =>
        (new Money(0.10m) * 3 + new Money(0.20m)).Should().Be(new Money(0.50m));
}
