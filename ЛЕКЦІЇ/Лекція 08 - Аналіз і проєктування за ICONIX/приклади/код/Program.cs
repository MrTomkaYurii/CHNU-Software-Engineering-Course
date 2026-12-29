using Demo;
using Shop;

Console.OutputEncoding = System.Text.Encoding.UTF8;
System.Globalization.CultureInfo.CurrentCulture = new("uk-UA");
(string Title, Action Run)[] demos =
[
    ("Основний потік: оформити й оплатити (3.1)", () => { var w = new World(); Submit(w); Bank(w, w.Pay("оп-1", true)); }),
    ("Альтернатива 4а: товару бракує (3.1)", () => { var w = new World(); w.Stock.Free[(3, "КАВА-07")] = 0; Submit(w); }),
    ("Альтернатива 5а: банк відмовив, друга спроба (3.1)", () => { var w = new World(); Submit(w); Bank(w, w.Pay("оп-1", false)); Console.WriteLine(w.Service.RetryPayment("З-1041")); Bank(w, w.Pay("оп-2", true)); }),
    ("Оплата прийшла після скасування (3.4)", () => { var w = new World(); Submit(w); w.Clock.Now = w.Clock.Now.AddMinutes(31); Console.WriteLine("...минула 31 хвилина"); w.Service.CancelExpired(); Bank(w, w.Pay("оп-1", true)); }),
    ("Тести варіанта використання (3.5)", () => { World.Loud = false; Tests.Run(); }),
    ("Метрики класів кейсу (4.4)", () => ClassMetrics.Table(typeof(OrdersController), typeof(OrderService), typeof(Order), typeof(OrderItem), typeof(PickupCodes))),
    ("Клас-комбайн до поділу і його частини (4.3, 4.4)", () => { ClassMetrics.Table(typeof(Before.OrderManager), typeof(After.OrderDesk), typeof(After.Mailer), typeof(After.PriceBook)); int i = 1; foreach (var p in new ClassMetrics(typeof(Before.OrderManager)).Parts) Console.WriteLine($"  частина {i++}: {p}"); }),
];

if (args.Length > 0 && args[0] == "all") { for (int i = 1; i <= demos.Length; i++) Show(i); return; }
if (args.Length > 0 && int.TryParse(args[0], out int n) && n >= 1 && n <= demos.Length) { Show(n); return; }
while (true)
{
    Console.WriteLine("\nЛекція 8. Демонстрації");
    for (int i = 0; i < demos.Length; i++) Console.WriteLine($"  {i + 1}. {demos[i].Title}");
    Console.Write("Номер (порожньо: вихід): ");
    string? s = Console.ReadLine();
    if (string.IsNullOrWhiteSpace(s)) return;
    if (int.TryParse(s, out int k) && k >= 1 && k <= demos.Length) Show(k);
}

void Show(int k) { World.Loud = true; Console.WriteLine($"\n=== {k}. {demos[k - 1].Title} ==="); demos[k - 1].Run(); }
static void Submit(World w)
{
    Console.WriteLine("Покупець -> :OrdersController.Submit(кошик к1, магазин 3)");
    Console.WriteLine("Покупець <- " + w.Controller.Submit(new("к1", 3, "Олена", "+380501112233", "olena@example.com")));
}
static void Bank(World w, Payment p)
{
    Console.WriteLine($"Банк -> :OrdersController.BankCallback({p.OperationId}, {(p.Approved ? "схвалено" : "відмова")})");
    Console.WriteLine("Банк <- " + w.Controller.BankCallback("З-1041", p) + $"   стан: {w.Orders.Find("З-1041")!.State}, код: {w.Orders.Find("З-1041")!.PickupCode ?? "немає"}");
}
