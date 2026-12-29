namespace Lecture11;

/// <summary>Граф керування PlaceOrder і покриття (5.3).</summary>
static class WhiteBox
{
    public static readonly (int From, int To)[] Graph = [(1, 2), (1, 3), (3, 4), (4, 5), (5, 4), (4, 6), (6, 7), (6, 8), (2, 9), (7, 9), (8, 9)];
    public static int Complexity((int From, int To)[] g) => g.Length - g.SelectMany(e => new[] { e.From, e.To }).Distinct().Count() + 2;

    static readonly HashSet<string> Hit = [];
    static bool C(string name, bool v) { Hit.Add($"{name}={(v ? "так" : "ні")}"); return v; }
    static void Node(params int[] n) { foreach (var i in n) Hit.Add("в" + i); }

    /// <summary>Скелет методу з лекції 8: лише розгалуження.</summary>
    public static string PlaceOrder(int lines, bool enough)
    {
        Node(1); if (C("порожній", lines == 0)) { Node(2, 9); return "відмова"; }
        Node(3); for (int i = 0; C("ще рядок", i < lines); i++) Node(4, 5);
        Node(4, 6); if (C("бракує", !enough)) { Node(7, 9); return "бракує товару"; }
        Node(8, 9); return "оформлено";
    }
    public static (int Nodes, int Branches) Cover(params (int Lines, bool Enough)[] tests)
    { Hit.Clear(); foreach (var t in tests) PlaceOrder(t.Lines, t.Enough); return (Hit.Count(h => h[0] == 'в'), Hit.Count(h => h[0] != 'в')); }

    /// <summary>Рішення з двох умов: CanBePaid.</summary>
    public static bool CanBePaid(bool placed, bool inTime) => placed && inTime;
    public static bool CanBePaidWrong(bool placed, bool inTime) => placed || inTime;

    public static void Run()
    {
        Console.WriteLine($"PlaceOrder: вершин 9, дуг {Graph.Length}, V(G) = {Graph.Length} − 9 + 2 = {Complexity(Graph)}\n");
        Console.WriteLine("тести                                   вершин із 9   гілок із 6");
        void Row(string t, params (int, bool)[] x) { var c = Cover(x); Console.WriteLine($"{t,-40}{c.Nodes,8} {c.Branches,12}"); }
        Row("лише успіх", (2, true));
        Row("успіх + порожній кошик", (2, true), (0, true));
        Row("успіх + порожній + бракує", (2, true), (0, true), (2, false));
        Console.WriteLine("\nplaced  inTime   && (вірно)  || (помилка)");
        foreach (var (a, b) in new[] { (true, true), (false, false), (true, false), (false, true) })
            Console.WriteLine($"{a,-7} {b,-8} {CanBePaid(a, b),-11} {CanBePaidWrong(a, b),-8} {(CanBePaid(a, b) != CanBePaidWrong(a, b) ? "← видно" : "")}");
        Console.WriteLine("Перші два рядки покривають обидві гілки й обидва значення кожної умови, а помилки не бачать.");
    }
}
