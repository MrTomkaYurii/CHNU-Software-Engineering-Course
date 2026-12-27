namespace Lecture11;

/// <summary>Знижка від суми та її зіпсовані варіанти (5.1).</summary>
static class Boundaries
{
    /// <summary>До 5000 грн 0 %, від 5000 до 10 000 не включно 5 %, від 10 000 10 %. Від'ємна сума заборонена.</summary>
    public static int Percent(decimal sum) => sum < 0 ? throw new ArgumentOutOfRangeException(nameof(sum)) : sum >= 10000 ? 10 : sum >= 5000 ? 5 : 0;

    public static readonly (string Name, Func<decimal, int> F)[] Mutants =
    [
        ("на 5000 «>» замість «>=»",       s => Neg(s) ? s >= 10000 ? 10 : s > 5000 ? 5 : 0 : 0),
        ("на 10000 «>» замість «>=»",      s => Neg(s) ? s > 10000 ? 10 : s >= 5000 ? 5 : 0 : 0),
        ("межа 5001 замість 5000",         s => Neg(s) ? s >= 10000 ? 10 : s >= 5001 ? 5 : 0 : 0),
        ("межа 9999 замість 10000",        s => Neg(s) ? s >= 9999 ? 10 : s >= 5000 ? 5 : 0 : 0),
        ("переставлено перевірки",         s => Neg(s) ? s >= 5000 ? 5 : s >= 10000 ? 10 : 0 : 0),
        ("переплутано 5 і 10 %",           s => Neg(s) ? s >= 10000 ? 5 : s >= 5000 ? 10 : 0 : 0),
        ("немає перевірки на від'ємну",    s => s >= 10000 ? 10 : s >= 5000 ? 5 : 0),
        ("нуль теж заборонено",            s => s <= 0 ? throw new ArgumentOutOfRangeException(nameof(s)) : Percent(s)),
    ];
    static bool Neg(decimal s) => s < 0 ? throw new ArgumentOutOfRangeException(nameof(s)) : true;

    public static readonly (string Name, decimal[] Values)[] Sets =
    [
        ("по одному з класу (4)",        [-100, 2500, 7500, 50000]),
        ("дві точки на межу (6)",        [-.01m, 0, 4999.99m, 5000, 9999.99m, 10000]),
        ("три точки на межу (9)",        [-.01m, 0, .01m, 4999.99m, 5000, 5000.01m, 9999.99m, 10000, 10000.01m]),
        ("випадкові 100 із 0…20 000",    [.. RandomSums(100)]),
    ];
    static IEnumerable<decimal> RandomSums(int n) { var r = new Random(1); for (int i = 0; i < n; i++) yield return r.Next(0, 2_000_001) / 100m; }

    public static string Outcome(Func<decimal, int> f, decimal v) { try { return f(v) + " %"; } catch (ArgumentOutOfRangeException) { return "відмова"; } }
    public static bool Kills(decimal[] set, Func<decimal, int> mutant) => set.Any(v => Outcome(Percent, v) != Outcome(mutant, v));

    public static void Run()
    {
        for (int k = 0; k < Sets.Length; k++) Console.WriteLine($"  {(char)('А' + k)}: {Sets[k].Name}");
        Console.WriteLine($"\n{"зіпсований варіант",-32} А  Б  В  Г");
        foreach (var m in Mutants) Console.WriteLine($"{m.Name,-32}" + string.Concat(Sets.Select(s => Kills(s.Values, m.F) ? " + " : " . ")));
        Console.WriteLine($"{"виявлено з " + Mutants.Length,-32}" + string.Concat(Sets.Select(s => $" {Mutants.Count(m => Kills(s.Values, m.F))} ")));
        Console.WriteLine($"\nІмовірність, що випадкова сума з копійками влучить точно в 5000,00: 1 з {2_000_001:N0}");
    }
}
