using Shop.Domain.Orders;

namespace Shop.Domain.Tests;

public class PhoneNumberTests
{
    [Theory]
    [InlineData("+380501234567")]
    [InlineData("+380 50 123 45 67")]
    [InlineData("+380 (50) 123-45-67")]
    public void Parse_DifferentSpelling_GivesSameValue(string text) =>
        PhoneNumber.Parse(text).Value.Should().Be("+380501234567");

    [Theory]
    [InlineData(null)]                  // нічого
    [InlineData("")]                    // порожньо
    [InlineData("0501234567")]          // без коду країни
    [InlineData("+38050123456")]        // на цифру менше
    [InlineData("+3805012345678")]      // на цифру більше
    [InlineData("+48501234567")]        // інша країна
    [InlineData("+38050123456a")]       // літера
    public void TryParse_WrongNumber_ReturnsFalse(string? text) =>
        PhoneNumber.TryParse(text, out _).Should().BeFalse();
}
