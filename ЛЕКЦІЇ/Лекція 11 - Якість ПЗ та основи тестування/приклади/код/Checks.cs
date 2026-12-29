namespace Lecture11;

/// <summary>Перевірки чисел, наведених у тексті лекції.</summary>
static class Checks
{
    static int n, ok;
    static void Is(string name, bool good) { n++; if (good) ok++; Console.WriteLine($"  {(good ? "+" : "-")} Я-{n:00}  {name}"); }
    static bool Near(double a, double b, double e) => Math.Abs(a - b) <= e;
    public static int Run()
    {
        n = ok = 0;
        Is("A = 400 / 402 = 99,502 %", Near(Reliability.Availability(400, 2), .99502, 1e-5));
        Is("R(MTTF) = 1/e = 0,368", Near(Reliability.R(400, 1 / 400.0), .3679, 1e-4));
        Is("Послідовне з'єднання гірше за найгіршу ланку", Reliability.Series(.999, .998, .995) < .995);
        Is("2 із 3 для r = 0,99 дає 0,999702", Near(Reliability.TwoOfThree(.99), .999702, 1e-6));
        Is("2 із 3 для r < 0,5 гірше за один елемент", Reliability.TwoOfThree(.4) < .4);
        var jm = Reliability.JelinskiMoranda(Reliability.Ntds); Is("NTDS: N = 31,2; φ = 0,00685", Near(jm.N, 31.2, .05) && Near(jm.Phi, .00685, 1e-5));
        Is("Знижка: по одному з класу пропускає межі", Boundaries.Mutants.Count(m => Boundaries.Kills(Boundaries.Sets[0].Values, m.F)) == 3);
        Is("Знижка: шість граничних точок ловлять 8 із 8", Boundaries.Mutants.All(m => Boundaries.Kills(Boundaries.Sets[1].Values, m.F)));
        Is("Таблиця рішень: 8 правил, 4 різні дії та одна неможлива", new[] { true, false }.SelectMany(p => new[] { true, false }.SelectMany(i => new[] { true, false }.Select(l => Combinations.Decide(p, i, l)))).Distinct().Count() == 5);
        var rows = Combinations.Pairwise([3, 3, 3, 3], 1); Is("Попарно: покрито всі 54 пари", rows.SelectMany(Combinations.Pairs).Distinct().Count() == 54);
        Is("Усі переходи не знаходять пізньої оплати, усі клітинки знаходять", !States.Finds(States.Levels[1].Paths) && States.Finds(States.Levels[2].Paths));
        Is("V(G) методу PlaceOrder дорівнює 4", WhiteBox.Complexity(WhiteBox.Graph) == 4);
        Is("Три тести покривають 9 вершин і 6 гілок", WhiteBox.Cover((2, true), (0, true), (2, false)) == (9, 6));
        Is("Засів: 40 · 20 / 16 = 50", Metrics.Seeded(20, 16, 40) == 50);
        Console.WriteLine($"Виконано {ok} з {n}");
        return n - ok;
    }
}
