#:property PublishAot=false
// Гроші продукту: один клієнт, супровід проти переписування, A/B-тест.  dotnet run economics.cs
Console.OutputEncoding = System.Text.Encoding.UTF8;

// 1. Один клієнт «Системи замовлень» (навчальні числа)
decimal pricePerShop = 900, shopsPerClient = 2.6m, margin = 0.75m, churn = 0.03m, marketing = 96_000, sales = 54_000;
int newClients = 10;
decimal arpu = pricePerShop * shopsPerClient, ltv = arpu * margin / churn, cac = (marketing + sales) / newClients;
Console.WriteLine($"ARPU {arpu:0} грн/міс, LTV {ltv:0} грн, CAC {cac:0} грн, LTV/CAC {ltv / cac:0.0}, окупність {cac / (arpu * margin):0.0} міс.");
foreach (var c in new[] { 0.02m, 0.03m, 0.05m, 0.08m })
    Console.WriteLine($"  відтік {c:P0}: клієнт лишається {1 / c:0} міс., LTV {arpu * margin / c:0}, LTV/CAC {arpu * margin / c / cac:0.0}");

// 2. Супроводжувати, переробляти частинами чи переписати: витрати за роками, тис. грн
var options = new (string Name, double[] Cost)[]
{
    ("Лишити як є", [600, 720, 864, 1037, 1244]),               // +20 % щороку: складність росте
    ("Частинами", [1000, 900, 550, 420, 440]),
    ("Переписати", [1900, 1500, 450, 380, 400]),                // два роки живуть обидві системи
};
Console.WriteLine();
foreach (var (name, cost) in options)
{
    double sum = 0; var total = cost.Select(c => sum += c).ToArray();
    double present = cost.Select((c, year) => c / Math.Pow(1.15, year)).Sum();
    Console.WriteLine($"{name,-12} разом за роками: {string.Join("  ", total.Select(t => $"{t,5:0}"))}   зведена вартість (15 %): {present:0}");
}

// 3. A/B-тест: чи справді новий заголовок кращий
Console.WriteLine();
foreach (var (n, a, b) in new[] { (1000, 30, 38), (4000, 120, 152), (8000, 240, 304) })
{
    double pa = (double)a / n, pb = (double)b / n, p = (double)(a + b) / (2 * n);
    double z = (pb - pa) / Math.Sqrt(p * (1 - p) * 2 / n);
    Console.WriteLine($"{n} відвідувачів на варіант: {pa:P1} проти {pb:P1}, p = {2 * (1 - Normal(z)):0.000}");
}
static double Normal(double x)       // функція розподілу; наближення Абрамовіца і Стіган
{
    double t = 1 / (1 + 0.2316419 * x), d = Math.Exp(-x * x / 2) / Math.Sqrt(2 * Math.PI);
    return 1 - d * t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
}
