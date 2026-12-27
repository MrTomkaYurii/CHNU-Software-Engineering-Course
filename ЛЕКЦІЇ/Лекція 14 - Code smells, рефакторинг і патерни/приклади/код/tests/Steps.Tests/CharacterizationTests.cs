using System.Globalization;
using Common;

/// <summary>Характеризаційні тести: що стара програма робила, те кожен крок має робити й далі.</summary>
public class CharacterizationTests
{
    public CharacterizationTests() => CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("uk-UA");

    private static readonly string[] deliveries = ["store", "courier", "post", "pigeon"];
    private static readonly string[] promos = ["", "TEA10", "MINUS100", "XXX"];
    private static readonly string[] houses = ["4", ""];
    private static readonly string[] phones = ["+380501234567", "0501234567"];
    private static readonly string[] actions = ["", "pay,send,done", "send,done", "cancel", "pay,pay,cancel", "pay,send,cancel,dance"];
    private static readonly string[][] baskets =
    [
        [], ["TEA;1"], ["TEA;5"], ["TEA;25"], ["COFFEE;3", "CUP;5"], ["SET;1"], ["SET;1", "TEA;99"],
        ["SET;2", "TEA;1"], ["TEA;0"], ["CAKE;1"],
    ];

    public static List<Scenario> All => [.. from d in deliveries from b in baskets from p in promos from h in houses from f in phones from a in actions select new Scenario(d, b, p, h, f, a)];

    /// <summary>Еталон знято з початкового коду, а не з вимог.</summary>
    private static readonly Lazy<string[]> golden = new(() => [.. All.Select(new Step00.Harness().Run)]);

    public static IHarness Create(string step) => (IHarness)Activator.CreateInstance(typeof(IHarness).Assembly.GetType(step + ".Harness")!)!;

    private static List<string> Differences(string step)
    {
        var h = Create(step);
        return [.. All.Select((s, i) => (s, was: golden.Value[i], now: h.Run(s))).Where(x => x.was != x.now).Select(x => $"{x.s}\n  було:  {x.was.Trim()}\n  стало: {x.now.Trim()}")];
    }

    [Theory]
    [InlineData("Step01")] [InlineData("Step02")] [InlineData("Step03")]
    [InlineData("Step04")] [InlineData("Step05")] [InlineData("Step06")]
    [InlineData("Step07")] [InlineData("Step08")] [InlineData("Step09")]
    public void Step_BehavesLikeTheOriginal(string step)
    {
        var diff = Differences(step);
        Assert.True(diff.Count == 0, $"{step}: відмінностей {diff.Count} із {All.Count}. Перша:\n{diff.FirstOrDefault()}");
    }

    /// <summary>Невинна перестановка: доставку розпізнали на початку. Змінилося, яку помилку бачить покупець.</summary>
    [Fact]
    public void Mistake_IsCaughtByGoldenMaster()
    {
        var diff = Differences("Step05Mistake");
        TestContext.Current.TestOutputHelper!.WriteLine($"Відмінностей {diff.Count} із {All.Count}. Перша:\n{diff[0]}");
        Assert.NotEmpty(diff);
    }

    [Fact]
    public void Golden_Sample()
    {
        TestContext.Current.TestOutputHelper!.WriteLine($"Сценаріїв: {All.Count}, різних відповідей: {golden.Value.Distinct().Count()}\n" + new Step00.Harness().Run(new("post", ["SET;1", "TEA;99"], "TEA10", "4", phones[0], "pay,send,done")));
    }
}
