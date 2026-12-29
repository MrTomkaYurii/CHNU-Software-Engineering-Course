#:property PublishAot=false
// Гроші продукту: один клієнт, супровід проти переписування, A/B-тест, строк заявки, сторінка довідки, беззбитковість, купити чи розробити.  dotnet run economics.cs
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
Console.WriteLine($"щоб помітити різницю 3,0 % і 3,8 %, потрібно приблизно {16 * 0.034 * (1 - 0.034) / Math.Pow(0.008, 2):0} відвідувачів на варіант");

// 4. Скільки триватиме заявка: не думка, а журнал десяти попередніх (години роботи)
Console.WriteLine();
double[] past = [3, 4, 4, 5, 6, 6, 7, 9, 14, 32];
Console.WriteLine($"адаптивні заявки: медіана {(past[4] + past[5]) / 2:0} год, середнє {past.Average():0} год, дев'ять із десяти вклалися в {past[8]:0} год");
double added = 3_600, changed = 1_200, size = 24_000, act = (added + changed) / size;
Console.WriteLine($"річна частка змін ACT = ({added:0} + {changed:0}) / {size:0} = {act:P0}; супровід за рік {act * 1_200:0} тис. грн");

// 5. Чи окупиться сторінка довідки: написати 3 год, підтримувати 0,5 год на місяць, питання забирає по 15 хв у двох людей
Console.WriteLine();
foreach (var questions in new[] { 1, 6, 30 })
{
    double saved = questions * 0.5 * 2 / 3 - 0.5;               // сторінка відповідає на два питання з трьох
    Console.WriteLine($"{questions,2} питань на місяць: виграш {saved,5:0.0} год на місяць, {(saved > 0 ? $"окупиться за {3 / saved:0.0} міс." : "не окупиться ніколи")}");
}

// 6. Скільки клієнтів треба, щоб не працювати в збиток, і чи дійдемо туди
Console.WriteLine();
double perClient = 2_340 * 0.75, fixedCost = 320_000, joined = 10, leave = 0.03, clients = 40; int need = (int)Math.Ceiling(fixedCost / perClient), months = 0;
while (clients < need) { clients = clients * (1 - leave) + joined; months++; }
Console.WriteLine($"сталі витрати {fixedCost:0} грн на місяць / {perClient:0} грн з клієнта = {need} клієнти; з 40 нинішніх дійдемо за {months} міс.; стеля росту {joined / leave:0} клієнтів");
double market = 2_400 * 0.6 * 0.4;
Console.WriteLine($"мереж, яким ми підходимо: 2400 x 60 % x 40 % = {market:0}; потрібна частка ринку {need / market:P0}");
double users = 10_000, server = 4, price = 149;
Console.WriteLine($"freemium: {users:0} людей коштують {users * server:0} грн; 2 % платників дають {users * 0.02 * price:0} грн; щоб вийти в нуль, має платити {server / price:P1}");

// 7. Купити чи розробити: п'ять років, тис. грн, мережа з 12 магазинів
Console.WriteLine();
double licence = 0.9 * 12 * 12, buy = 180 + 60 + 50 + 5 * (licence + 40), build = 1_200 + Enumerable.Range(0, 5).Sum(y => 240 * Math.Pow(1.1, y));
Console.WriteLine($"купити: впровадження 180 + навчання 60 + вихід 50 + 5 x (плата {licence:0.0} + зв'язок із касою 40) = {buy:0}; розробити: 1200 + супровід = {build:0}; різниця {build - buy:0}");
static double Normal(double x)       // функція розподілу; наближення Абрамовіца і Стіган
{
    double t = 1 / (1 + 0.2316419 * x), d = Math.Exp(-x * x / 2) / Math.Sqrt(2 * Math.PI);
    return 1 - d * t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
}
