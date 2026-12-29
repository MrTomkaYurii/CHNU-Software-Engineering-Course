using Shop.Domain.Common;

namespace Shop.Domain.Orders;

/// <summary>Код видачі: рівно чотири цифри (ФВ-8.1).</summary>
public sealed record PickupCode
{
    public PickupCode(string value)
    {
        if (value is not { Length: 4 } || !value.All(char.IsAsciiDigit))
            throw new DomainException("Код видачі складається з чотирьох цифр");
        Value = value;
    }

    public string Value { get; }

    public override string ToString() => Value;
}
