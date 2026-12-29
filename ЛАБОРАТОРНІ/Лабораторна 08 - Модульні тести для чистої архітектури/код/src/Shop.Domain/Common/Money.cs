using System.Globalization;

namespace Shop.Domain.Common;

/// <summary>Сума в гривнях: не від'ємна, не більше двох знаків після коми (ФВ-10.1).</summary>
public readonly record struct Money
{
    public static readonly Money Zero = new(0);

    public Money(decimal amount)
    {
        if (amount < 0)
            throw new DomainException("Сума не може бути від'ємною");
        if (decimal.Round(amount, 2) != amount)
            throw new DomainException("Сума має не більше двох знаків після коми");
        Amount = amount;
    }

    public decimal Amount { get; }

    public static Money operator +(Money a, Money b) => new(a.Amount + b.Amount);
    public static Money operator *(Money price, int quantity) => new(price.Amount * quantity);

    public override string ToString() => Amount.ToString("0.00", CultureInfo.InvariantCulture) + " грн";
}
