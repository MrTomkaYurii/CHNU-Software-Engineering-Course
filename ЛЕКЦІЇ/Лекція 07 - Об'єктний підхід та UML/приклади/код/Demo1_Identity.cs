namespace Lecture07;

/// <summary>Сутність порівнюють за ідентичністю, значення за вмістом.</summary>
static class Demo1
{
    class Bike(string number, int charge) { public string Number { get; } = number; public int Charge { get; set; } = charge; }
    record Money(decimal Sum, string Currency);

    public static void Run()
    {
        var a = new Bike("17", 80);
        var b = new Bike("17", 80);
        var c = a;
        Console.WriteLine($"два велосипеди з однаковими полями: a == b  {a == b}");
        Console.WriteLine($"два посилання на один велосипед:    a == c  {a == c}");
        c.Charge = 15;
        Console.WriteLine($"змінили c.Charge, a.Charge тепер    {a.Charge}, b.Charge лишився {b.Charge}");
        Console.WriteLine($"гроші, об'єкт-значення: 50 грн == 50 грн  {new Money(50, "UAH") == new Money(50, "UAH")}");
    }
}
