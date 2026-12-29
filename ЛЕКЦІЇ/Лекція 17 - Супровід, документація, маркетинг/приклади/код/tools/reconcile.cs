#:property PublishAot=false
// Звірка після перенесення: кількість рядків, суми, а потім кожен рядок.  dotnet run reconcile.cs -- <стара.csv> <нова.csv>
using System.Globalization;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var culture = new NumberFormatInfo { NumberDecimalSeparator = "," };
var before = Read(args[0]); var after = Read(args[1]); int problems = 0;

Line("рядків", before.Count, after.Count);
Line("штук", before.Values.Sum(r => r.Count), after.Values.Sum(r => r.Count));
Line("вартість, грн", before.Values.Sum(r => r.Count * r.Price), after.Values.Sum(r => r.Count * r.Price));
Console.WriteLine();
foreach (var (key, old) in before)
{
    if (!after.TryGetValue(key, out var now)) Problem($"{key}: немає в новій системі");
    else if (now != old) Problem($"{key}: було {old.Count} шт. по {old.Price.ToString("0.00", culture)}, стало {now.Count} по {now.Price.ToString("0.00", culture)}");
}
foreach (var key in after.Keys.Except(before.Keys)) Problem($"{key}: зайвий рядок");
Console.WriteLine($"Розбіжностей: {problems}");
return problems == 0 ? 0 : 1;

void Problem(string text) { problems++; Console.WriteLine(text); }
void Line(string name, decimal a, decimal b) => Console.WriteLine($"{name,-14} {a.ToString("0.##", culture),10} {b.ToString("0.##", culture),10}   {(a == b ? "збіглося" : "НІ")}");
Dictionary<string, (int Count, decimal Price)> Read(string path) => File.ReadLines(path).Skip(1).Where(l => l != "").Select(l => l.Split(';'))
    .ToDictionary(c => $"{c[0]} {c[1]}", c => (int.Parse(c[2]), decimal.Parse(c[3], culture)));
