using Lecture11;

Console.OutputEncoding = System.Text.Encoding.UTF8;
System.Globalization.CultureInfo.CurrentCulture = new("uk-UA");
(string Title, Action Run)[] demos =
[
    ("Показники надійності й доступність (2.2)", Reliability.Metrics),
    ("Скільки помилок лишилося: дані NTDS (2.3)", Reliability.Growth),
    ("Голосування трьох версій (2.4)", Reliability.Versions),
    ("Граничні значення проти восьми помилок (5.1)", Boundaries.Run),
    ("Таблиця рішень: скасування й повернення (5.2)", Combinations.Table),
    ("Попарне покриття (5.2)", Combinations.PairDemo),
    ("Рівні покриття автомата (5.2)", States.Run),
    ("Граф керування і покриття коду (5.3)", WhiteBox.Run),
    ("Метрики випуску та засів помилок (6.3)", Metrics.Run),
    ("Перевірки чисел із лекції", () => Checks.Run()),
];
if (args.Length > 0 && args[0] == "all") { for (int i = 1; i <= demos.Length; i++) Show(i); return; }
if (args.Length > 0 && int.TryParse(args[0], out int n) && n >= 1 && n <= demos.Length) { Show(n); return; }
while (true)
{
    Console.WriteLine("\nЛекція 11. Демонстрації");
    for (int i = 0; i < demos.Length; i++) Console.WriteLine($"  {i + 1,2}. {demos[i].Title}");
    Console.Write("Номер (порожньо: вихід): ");
    string? s = Console.ReadLine();
    if (string.IsNullOrWhiteSpace(s)) return;
    if (int.TryParse(s, out int k) && k >= 1 && k <= demos.Length) Show(k);
}
void Show(int k) { Console.WriteLine($"\n=== {k}. {demos[k - 1].Title} ==="); demos[k - 1].Run(); }
