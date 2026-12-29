namespace Orders.Bll;

/// <summary>Знижка за сумою: до 5 000 грн немає, від 5 000 п'ять відсотків, від 10 000 десять.</summary>
public static class Discount
{
    public static decimal Rate(decimal sum)
    {
        if (sum < 0) throw new ArgumentOutOfRangeException(nameof(sum), "Сума не може бути від'ємною");
        if (sum >= 10_000m) return 0.10m;
        if (sum >= 5_000m) return 0.05m;
        return 0m;
    }

    public static decimal Apply(decimal sum) =>
        Math.Round(sum * (1 - Rate(sum)), 2, MidpointRounding.AwayFromZero);
}
