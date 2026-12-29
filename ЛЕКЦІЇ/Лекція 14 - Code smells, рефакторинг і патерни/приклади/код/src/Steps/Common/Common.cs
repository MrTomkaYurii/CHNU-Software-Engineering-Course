namespace Common;

/// <summary>Один сценарій для всіх кроків: що замовили й що робили далі.</summary>
public record Scenario(string Delivery, string[] Items, string Promo, string House, string Phone, string Actions)
{
    public override string ToString() => $"{Delivery} | {string.Join(",", Items)} | {Promo} | буд. {House} | {Phone} | {Actions}";
}

/// <summary>Кожен крок має свій перехідник із цим інтерфейсом. Змінилася сигнатура, правимо одне місце.</summary>
public interface IHarness { string Run(Scenario s); }

/// <summary>Довідник товарів: ціна, вага, категорія. Під час рефакторингу не змінюється.</summary>
public static class Catalog
{
    public static readonly Dictionary<string, (string Name, decimal Price, decimal Weight, string Category)> Items = new()
    {
        ["TEA"] = ("Чай", 200m, 0.1m, "чай"),
        ["COFFEE"] = ("Кава", 350m, 0.25m, "кава"),
        ["CUP"] = ("Чашка", 150m, 0.4m, "посуд"),
        ["SET"] = ("Сервіз", 5000m, 3.5m, "посуд"),
    };
}
