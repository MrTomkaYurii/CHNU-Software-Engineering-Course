using System.Text.RegularExpressions;
using Shop.Domain.Common;

namespace Shop.Domain.Orders;

/// <summary>Український номер у вигляді +380XXXXXXXXX. Пробіли, дужки й дефіси відкидаємо.</summary>
public sealed partial record PhoneNumber
{
    private PhoneNumber(string value) => Value = value;

    public string Value { get; }

    public static bool TryParse(string? text, out PhoneNumber? phone)
    {
        var digits = Separators().Replace(text ?? "", "");
        phone = Pattern().IsMatch(digits) ? new PhoneNumber(digits) : null;
        return phone is not null;
    }

    public static PhoneNumber Parse(string? text) =>
        TryParse(text, out var phone) ? phone! : throw new DomainException($"Хибний номер телефону: {text}");

    public override string ToString() => Value;

    [GeneratedRegex(@"[\s()\-]")]
    private static partial Regex Separators();

    [GeneratedRegex(@"^\+380[0-9]{9}\z")]
    private static partial Regex Pattern();
}
