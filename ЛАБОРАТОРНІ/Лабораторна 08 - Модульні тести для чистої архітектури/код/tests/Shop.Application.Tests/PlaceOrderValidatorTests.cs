using FluentValidation.TestHelper;
using Shop.Application.Orders;

namespace Shop.Application.Tests;

public class PlaceOrderValidatorTests
{
    private static readonly PlaceOrderCommand Valid =
        new(1, "Олена", "+380501234567", "olena@example.com",
            [new CartLine("TEA-01", 1)]);

    private readonly PlaceOrderValidator sut = new();

    [Fact]
    public void Validate_CorrectCommand_HasNoErrors() =>
        sut.TestValidate(Valid).ShouldNotHaveAnyValidationErrors();

    [Theory]
    [InlineData("")]
    [InlineData("   ")]
    [InlineData(null)]
    public void Validate_EmptyName_HasError(string? name) =>
        sut.TestValidate(Valid with { Name = name! })
            .ShouldHaveValidationErrorFor(c => c.Name);

    [Theory]
    [InlineData(100, true)]
    [InlineData(101, false)]
    public void Validate_NameLengthAroundLimit_FollowsRule(int length, bool valid) =>
        sut.TestValidate(Valid with { Name = new string('а', length) })
            .IsValid.Should().Be(valid);

    [Fact]
    public void Validate_WrongPhone_ExplainsFormat() =>
        sut.TestValidate(Valid with { Phone = "12345" })
            .ShouldHaveValidationErrorFor(c => c.Phone)
            .WithErrorMessage("Номер телефону має вигляд +380XXXXXXXXX");

    [Theory]
    [InlineData(0, false)]
    [InlineData(1, true)]
    [InlineData(99, true)]
    [InlineData(100, false)]
    public void Validate_QuantityAroundLimits_FollowsRule(int quantity, bool valid) =>
        sut.TestValidate(Valid with { Lines = [new CartLine("TEA-01", quantity)] })
            .IsValid.Should().Be(valid);

    [Theory]
    [InlineData(0, false)]
    [InlineData(50, true)]
    [InlineData(51, false)]
    public void Validate_LineCountAroundLimits_FollowsRule(int count, bool valid)
    {
        var lines = Enumerable.Range(1, count).Select(i => new CartLine($"S-{i}", 1));

        sut.TestValidate(Valid with { Lines = [.. lines] }).IsValid.Should().Be(valid);
    }
}
