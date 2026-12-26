using System.Text;
using Shop.Host;

Console.OutputEncoding = Encoding.UTF8; Console.InputEncoding = Encoding.UTF8;
System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.GetCultureInfo("uk-UA");
(string Title, Action Run)[] demos =
[
    ("Резерв є, замовлення немає: одна транзакція", Demos.HalfDone), ("Два сервери скасовують те саме замовлення", Demos.TwoServers),
    ("Пошта лежить: таблиця вихідних подій", Demos.Outbox), ("Сага між двома сервісами", Demos.RunSaga), ("Запобіжник перед банком", Demos.Breaker),
    ("Скільки коштує виклик через HTTP", Demos.CallPrice), ("Метрики пакетів Мартіна", Demos.Metrics), ("Архітектурні правила", Demos.Rules), ("Дванадцять тестів", () => Tests.Run()),
];
if (args.Length > 0 && int.TryParse(args[0], out int one) && one >= 1 && one <= demos.Length) { Show(one); return; }
while (true)
{
    Console.WriteLine("\nЛекція 9. Архітектурні стилі та оцінка якості архітектури\n");
    for (int i = 0; i < demos.Length; i++) Console.WriteLine($"  {i + 1}. {demos[i].Title}");
    Console.Write("\nНомер демонстрації (порожньо = вихід): ");
    if (!int.TryParse(Console.ReadLine(), out int k) || k < 1 || k > demos.Length) return;
    Show(k);
}
void Show(int k) { Console.WriteLine($"\n{k}. {demos[k - 1].Title}\n"); demos[k - 1].Run(); }
