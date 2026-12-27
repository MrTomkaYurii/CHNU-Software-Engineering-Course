namespace Orders.UnitTests.Lessons;

/// <summary>Шість циклів TDD: кожна версія проходить свої приклади і падає на наступному.</summary>
[Trait("Навіщо", "Цикли TDD")]
public class TddSteps
{
    private static readonly (decimal Sum, decimal? Expected)[] Examples =
    [
        (100m, 100m), (5_000m, 4_750m), (10_000m, 9_000m),
        (5_000.10m, 4_750.10m), (5_000.30m, 4_750.29m), (-1m, null)          // null: очікуємо виняток
    ];

    private static readonly Func<decimal, decimal>[] Versions =
    [
        sum => sum,
        sum => sum >= 5_000m ? sum * 0.95m : sum,
        sum => sum * (1 - Rate(sum)),
        sum => Math.Round(sum * (1 - Rate(sum)), 2),
        sum => Math.Round(sum * (1 - Rate(sum)), 2, MidpointRounding.AwayFromZero),
        sum => sum < 0 ? throw new ArgumentOutOfRangeException(nameof(sum))
                       : Math.Round(sum * (1 - Rate(sum)), 2, MidpointRounding.AwayFromZero)
    ];

    private static decimal Rate(decimal sum) => sum switch { >= 10_000m => 0.10m, >= 5_000m => 0.05m, _ => 0m };

    [Fact]
    public void EachVersion_PassesItsExamples_AndFailsTheNextOne()
    {
        for (int v = 0; v < Versions.Length; v++)
        {
            for (int e = 0; e <= v; e++) Assert.True(Passes(Versions[v], Examples[e]), $"версія {v + 1}, приклад {e + 1}");
            if (v + 1 < Examples.Length) Assert.False(Passes(Versions[v], Examples[v + 1]), $"версія {v + 1} не впала на наступному");
        }
    }

    private static bool Passes(Func<decimal, decimal> f, (decimal Sum, decimal? Expected) example)
    {
        try { return f(example.Sum) == example.Expected; }
        catch (ArgumentOutOfRangeException) { return example.Expected is null; }
    }
}
