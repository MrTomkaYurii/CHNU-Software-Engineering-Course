namespace Lecture11;

/// <summary>Таблиця рішень і попарне покриття (5.2).</summary>
static class Combinations
{
    // --- таблиця рішень: ФВ-7 і ФВ-9 ---
    public static string Decide(bool paid, bool issued, bool late) =>
        issued ? !paid ? "неможливо" : late ? "відмовити" : "прийняти товар, повернути кошти" : paid ? "скасувати, повернути кошти" : "скасувати";

    public static void Table()
    {
        Console.WriteLine("сплачено  видано  понад 14 днів   дія");
        foreach (var p in new[] { true, false }) foreach (var i in new[] { true, false }) foreach (var l in new[] { true, false })
            Console.WriteLine($"{(p ? "так" : "ні"),-9} {(i ? "так" : "ні"),-7} {(!i ? "н/з" : l ? "так" : "ні"),-15} {Decide(p, i, l)}");
    }

    // --- попарне покриття: жадібний відбір ---
    public static List<int[]> Pairwise(int[] sizes, int seed = 1)
    {
        var need = new HashSet<(int, int, int, int)>();
        for (int a = 0; a < sizes.Length; a++) for (int b = a + 1; b < sizes.Length; b++)
            for (int x = 0; x < sizes[a]; x++) for (int y = 0; y < sizes[b]; y++) need.Add((a, x, b, y));
        var rnd = new Random(seed); var rows = new List<int[]>();
        while (need.Count > 0)
        {
            int[]? best = null; int gain = -1;
            for (int t = 0; t < 60; t++)
            {
                var first = need.ElementAt(rnd.Next(need.Count)); var row = Enumerable.Repeat(-1, sizes.Length).ToArray();
                row[first.Item1] = first.Item2; row[first.Item3] = first.Item4;
                foreach (var c in Enumerable.Range(0, sizes.Length).OrderBy(_ => rnd.Next()).Where(c => row[c] < 0))
                    row[c] = Enumerable.Range(0, sizes[c]).OrderBy(_ => rnd.Next()).MaxBy(v => Enumerable.Range(0, sizes.Length).Count(o => o != c && row[o] >= 0 && need.Contains(c < o ? (c, v, o, row[o]) : (o, row[o], c, v))));
                int g = Pairs(row).Count(need.Contains);
                if (g > gain) { gain = g; best = row; }
            }
            foreach (var q in Pairs(best!)) need.Remove(q);
            rows.Add(best!);
        }
        return rows;
    }
    public static IEnumerable<(int, int, int, int)> Pairs(int[] r) { for (int a = 0; a < r.Length; a++) for (int b = a + 1; b < r.Length; b++) yield return (a, r[a], b, r[b]); }

    static readonly string[] Names = ["браузер", "пристрій", "оплата", "покупець"];
    static readonly string[][] Values = [["Chrome", "Safari", "Firefox"], ["телефон", "планшет", "комп'ютер"], ["Visa", "Mastercard", "Apple Pay"], ["новий", "постійний", "гість"]];

    public static void PairDemo()
    {
        var rows = Enumerable.Range(1, 40).Select(s => Pairwise([3, 3, 3, 3], s)).MinBy(r => r.Count)!;
        Console.WriteLine($"4 параметри по 3 значення: {Math.Pow(3, 4):F0} комбінацій, пар значень 54, досить рядків: {rows.Count}\n");
        Console.WriteLine(" №  " + string.Concat(Names.Select(n => $"{n,-12}")));
        for (int i = 0; i < rows.Count; i++) Console.WriteLine($"{i + 1,2}  " + string.Concat(rows[i].Select((v, c) => $"{Values[c][v],-12}")));
        foreach (var k in new[] { 6, 10, 13 })
            Console.WriteLine($"{k,2} параметрів по 3 значення: {Math.Pow(3, k),9:N0} комбінацій, попарно {Enumerable.Range(1, 12).Min(s => Pairwise(Enumerable.Repeat(3, k).ToArray(), s).Count)} рядків");
    }
}
