namespace Shop.Host;

/// <summary>Функції придатності: архітектурні рішення, записані як перевірки.</summary>
public static class ArchRules
{
    public static readonly string[] Free = ["Shop.Orders", "Shop.Catalog"];                       // ядра не знають нікого
    public static readonly string[] Adapters = ["Shop.Data", "Shop.Payments", "Shop.Notifications"];

    public static List<string> Check(IReadOnlyCollection<(string From, string To)> edges)
    {
        var broken = new List<string>();
        foreach (var e in edges.Where(e => Free.Contains(e.From))) broken.Add($"АП-1. Ядро {e.From} залежить від {e.To}");
        foreach (var e in edges.Where(e => Adapters.Contains(e.From) && Adapters.Contains(e.To))) broken.Add($"АП-2. Адаптер {e.From} знає про адаптер {e.To}");
        foreach (var e in edges.Where(e => e.To == "Shop.Host")) broken.Add($"АП-3. {e.From} залежить від кореня збирання");
        if (PackageGraph.FindCycle(edges) is { } cycle) broken.Add("АП-4. Цикл: " + cycle);
        return broken;
    }
}
