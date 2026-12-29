using Orders.Bll;

namespace Orders.UnitTests.Lessons;

/// <summary>Властивості замість прикладів: перевіряємо те, що правда для будь-якої суми.</summary>
[Trait("Навіщо", "Тести за властивостями")]
public class Properties
{
    private static IEnumerable<decimal> Sums(int count)
    {
        var random = new Random(12);                         // сталий початок: падіння можна повторити
        for (int i = 0; i < count; i++) yield return random.Next(0, 2_000_000) / 100m;
    }

    [Fact]
    public void Discount_IsNeverNegativeAndNeverIncreasesPrice() =>
        Assert.All(Sums(10_000), sum => Assert.InRange(Discount.Apply(sum), 0m, sum));

    /// <summary>Здається очевидним: більша покупка не дешевша за меншу. Для сходинкової знижки це хибно.</summary>
    [Fact]
    public void BiggerSum_IsNotAlwaysMoreExpensive()
    {
        var sorted = Sums(10_000).Order().ToList();
        var broken = sorted.Zip(sorted.Skip(1)).Where(p => Discount.Apply(p.First) > Discount.Apply(p.Second)).ToList();
        foreach (var (a, b) in broken)
            TestContext.Current.TestOutputHelper!.WriteLine($"{a} -> {Discount.Apply(a)}, але {b} -> {Discount.Apply(b)}");
        Assert.Equal(2, broken.Count);                       // рівно на двох межах ставок
    }
}
