namespace Lecture11;

/// <summary>Метрики випуску (6.3) на умовних даних кейсу.</summary>
static class Metrics
{
    public static double Dre(int before, int after) => (double)before / (before + after);
    public static double Density(int defects, double kloc) => defects / kloc;
    public static double Seeded(int seeded, int seededFound, int realFound) => (double)realFound * seeded / seededFound;
    public static void Run()
    {
        (string R, double Kloc, int Req, int Code, int Test, int Prod)[] data = [("1.0", 12, 9, 31, 38, 14), ("1.1", 15, 8, 26, 30, 6), ("1.2", 17, 11, 30, 21, 3)];
        Console.WriteLine("випуск  тис. рядків  рецензія вимог  рецензія коду  тести  після випуску    DRE   щільність");
        foreach (var d in data) { int b = d.Req + d.Code + d.Test; Console.WriteLine($"{d.R,-7} {d.Kloc,10} {d.Req,14} {d.Code,14} {d.Test,7} {d.Prod,12} {Dre(b, d.Prod),10:P0} {Density(b + d.Prod, d.Kloc),9:F1}"); }
        Console.WriteLine($"\nЗасів помилок: заклали 20, знайшли 16 із них і 40 справжніх. Усього справжніх приблизно {Seeded(20, 16, 40):F0}, лишилося {Seeded(20, 16, 40) - 40:F0}");
    }
}
