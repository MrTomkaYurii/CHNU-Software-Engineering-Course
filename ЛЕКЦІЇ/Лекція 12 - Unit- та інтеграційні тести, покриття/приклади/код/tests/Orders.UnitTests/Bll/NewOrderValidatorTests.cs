using FluentValidation.TestHelper;
using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class NewOrderValidatorTests
{
    private readonly NewOrderValidator validator = new();
    private static readonly NewOrder Good = new(1, "+380501234567", [new Line("TEA", 1)]);

    [Fact]
    public void GoodOrder_HasNoErrors() => validator.TestValidate(Good).ShouldNotHaveAnyValidationErrors();

    [Theory]
    [InlineData("0501234567")]
    [InlineData("+38050123456")]
    [InlineData("+3805012345678")]
    [InlineData("+38050123456x")]
    public void BadPhone_IsReported(string phone) =>
        validator.TestValidate(Good with { Phone = phone }).ShouldHaveValidationErrorFor(o => o.Phone);

    [Theory]
    [InlineData(0, false), InlineData(1, true)]
    public void StoreId_Boundaries(int storeId, bool valid) =>
        Assert.Equal(valid, validator.Validate(Good with { StoreId = storeId }).IsValid);

    [Fact]
    public void EmptyCart_IsReported() =>
        validator.TestValidate(Good with { Lines = [] }).ShouldHaveValidationErrorFor(o => o.Lines)
                 .WithErrorMessage("Кошик порожній");

    [Theory]
    [InlineData(0, false), InlineData(1, true), InlineData(99, true), InlineData(100, false)]
    public void Quantity_Boundaries(int quantity, bool valid) =>
        Assert.Equal(valid, validator.Validate(Good with { Lines = [new Line("TEA", quantity)] }).IsValid);

    [Theory]
    [InlineData(50, true), InlineData(51, false)]
    public void CartSize_Boundaries(int count, bool valid) =>
        Assert.Equal(valid, validator.Validate(Good with { Lines = [.. Enumerable.Repeat(new Line("TEA", 1), count)] }).IsValid);
}
