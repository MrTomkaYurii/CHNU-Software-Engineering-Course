using Shop.Core;

namespace Shop.UnitTests;

public class PricingTests
{
    [Theory]
    [InlineData(1, 0)]
    [InlineData(4, 0)]
    [InlineData(5, 0.05)]
    [InlineData(9, 0.05)]
    [InlineData(10, 0.10)]
    public void Discount_grows_with_quantity(int quantity, double expected) =>
        Assert.Equal((decimal)expected, Pricing.Discount(quantity));

    [Theory]
    [InlineData(0)]
    [InlineData(-1)]
    public void Discount_rejects_non_positive_quantity(int quantity) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => Pricing.Discount(quantity));

    [Theory]
    [InlineData(95, 1, 175)]             // 95 + 80 доставка
    [InlineData(180, 5, 935)]            // 855 + 80
    [InlineData(1250, 1, 1250)]          // доставка безкоштовна
    [InlineData(100, 10, 980)]           // 900 після знижки, тож доставка платна
    public void Total_adds_delivery_after_discount(decimal price, int quantity, decimal expected) =>
        Assert.Equal(expected, Pricing.Total(price, quantity));
}
