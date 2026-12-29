using Orders.Bll;

namespace Orders.UnitTests.Lessons;

/// <summary>Сто відсотків покриття класу Discount і жодної перевірки. Так робити не можна.</summary>
[Trait("Навіщо", "Порожнє покриття")]
public class EmptyCoverage
{
    [Fact]
    public void Everything_IsExecuted_NothingIsChecked()
    {
        foreach (var sum in new[] { 1m, 5_000m, 10_000m }) Discount.Apply(sum);
        try { Discount.Rate(-1); } catch (ArgumentOutOfRangeException) { }
    }
}
