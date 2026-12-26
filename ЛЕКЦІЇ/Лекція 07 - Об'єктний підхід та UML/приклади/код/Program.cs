using Lecture07;

Console.OutputEncoding = System.Text.Encoding.UTF8;
(string Title, Action Run)[] demos =
[
    ("Ідентичність і значення (підрозділ 1.2)", Demo1.Run),
    ("Поліморфізм: три тарифи (1.2)", Demo2.Run),
    ("Підстановка: квадрат і список (1.3)", Demo3.Run),
    ("Велопрокат: діаграма класів у коді (4.4)", Demo4.Run),
    ("Автомат замовлення: матриця з коду (6.1)", Demo5.Run),
    ("Сліди: порядок подій без ланцюжка (5.1)", Demo6.Run),
    ("Розділення і з'єднання: маркери (6.3)", Demo7.Run),
];

if (args.Length > 0 && int.TryParse(args[0], out int n) && n >= 1 && n <= demos.Length) { Show(n); return; }
if (args.Length > 0 && args[0] == "all") { for (int i = 1; i <= demos.Length; i++) Show(i); return; }

while (true)
{
    Console.WriteLine("\nЛекція 7. Демонстрації");
    for (int i = 0; i < demos.Length; i++) Console.WriteLine($"  {i + 1}. {demos[i].Title}");
    Console.Write("Номер (порожньо: вихід): ");
    string? s = Console.ReadLine();
    if (string.IsNullOrWhiteSpace(s)) return;
    if (int.TryParse(s, out int k) && k >= 1 && k <= demos.Length) Show(k);
}

void Show(int k)
{
    Console.WriteLine($"\n=== {k}. {demos[k - 1].Title} ===");
    demos[k - 1].Run();
}
