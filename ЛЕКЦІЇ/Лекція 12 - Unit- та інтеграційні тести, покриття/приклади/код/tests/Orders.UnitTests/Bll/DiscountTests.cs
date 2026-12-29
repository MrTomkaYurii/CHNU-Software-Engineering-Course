using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class DiscountTests
{
    // decimal не можна записати в InlineData, а перетворення з double псує копійки
    public static TheoryData<decimal, decimal> Boundaries => new()
    {
        { 0m, 0m }, { 4_999.99m, 0m }, { 5_000m, 0.05m }, { 9_999.99m, 0.05m }, { 10_000m, 0.10m }
    };

    [Theory, MemberData(nameof(Boundaries))]
    public void Rate_AtBoundaries(decimal sum, decimal expected) => Assert.Equal(expected, Discount.Rate(sum));

    [Fact]
    public void Rate_NegativeSum_Throws()
    {
        var e = Assert.Throws<ArgumentOutOfRangeException>(() => Discount.Rate(-0.01m));
        Assert.Equal("sum", e.ParamName);
    }

    public static TheoryData<decimal, decimal> Sums => new()
    {
        { 100m, 100m }, { 5_000m, 4_750m }, { 10_000m, 9_000m },
        { 5_000.10m, 4_750.10m },          // 4 750,095: таке саме дало б і банківське округлення
        { 5_000.30m, 4_750.29m }           // 4 750,285: половину копійки округлюємо від нуля
    };

    [Theory, MemberData(nameof(Sums))]
    public void Apply_ReturnsRoundedSum(decimal sum, decimal expected) => Assert.Equal(expected, Discount.Apply(sum));
}
