namespace Lecture07;

public abstract class Tariff
{
    public abstract string Name { get; }
    /// <summary>Передумова: minutes >= 0. Післяумова: результат >= 0.</summary>
    public abstract decimal Cost(int minutes);
}
public class PerMinute(decimal rate) : Tariff { public override string Name => "Похвилинний"; public override decimal Cost(int m) => m * rate; }
public class Daily : Tariff { public override string Name => "Денний"; public override decimal Cost(int m) => 150 * (decimal)Math.Ceiling(Math.Max(m, 1) / 1440.0); }
public class Pass : Tariff { public override string Name => "Абонемент"; public override decimal Cost(int m) => 0; }

static class Demo2
{
    public static void Run()
    {
        // Спробуйте на парі: додайте клас Student зі знижкою. Цикл нижче міняти не доведеться.
        Tariff[] tariffs = [new PerMinute(3), new Daily(), new Pass()];
        foreach (Tariff t in tariffs) Console.WriteLine($"{t.Name,-12} за 40 хв: {t.Cost(40),6} грн");
    }
}
