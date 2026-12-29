#:property PublishAot=false
// Перевірка документації як коду:  dotnet run links.cs -- <тека з .md> [сьогодні]
// 1) посилання на файли й заголовки існують; 2) документ має власника; 3) його переглядали за останні 180 днів.
using System.Text.RegularExpressions;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var root = Path.GetFullPath(args[0]); var today = args.Length > 1 ? DateOnly.Parse(args[1]) : DateOnly.FromDateTime(DateTime.Today);
var files = Directory.GetFiles(root, "*.md", SearchOption.AllDirectories).Order(StringComparer.Ordinal).ToList();
int links = 0, problems = 0;
void Problem(string file, string text) { problems++; Console.WriteLine($"{Path.GetRelativePath(root, file).Replace('\\', '/')}: {text}"); }

foreach (var file in files)
{
    var text = File.ReadAllText(file);
    if (Field(text, "власник") is null) Problem(file, "немає власника");
    if (Field(text, "переглянуто") is not { } date) Problem(file, "немає дати перегляду");
    else if (DateOnly.Parse(date) < today.AddDays(-180)) Problem(file, $"не переглядали з {date}");

    foreach (Match m in Regex.Matches(text, @"\[[^\]]+\]\((?!https?:|mailto:)([^)#\s]*)(?:#([^)\s]+))?\)"))
    {
        links++;
        var target = m.Groups[1].Value == "" ? file : Path.GetFullPath(Path.Combine(Path.GetDirectoryName(file)!, m.Groups[1].Value));
        if (!File.Exists(target)) Problem(file, $"немає файлу {m.Groups[1].Value}");
        else if (m.Groups[2].Success && !Anchors(File.ReadAllText(target)).Contains(Uri.UnescapeDataString(m.Groups[2].Value))) Problem(file, $"немає заголовка #{m.Groups[2].Value}");
    }
}
Console.WriteLine($"Документів: {files.Count}, посилань: {links}, проблем: {problems}");
return problems == 0 ? 0 : 1;

static string? Field(string text, string name) => Regex.Match(text, $@"\A---\r?\n[\s\S]*?^{name}: *(.+?)\r?$[\s\S]*?^---", RegexOptions.Multiline) is { Success: true } m ? m.Groups[1].Value : null;
// Так само, як GitHub: малі літери, без розділових знаків, пробіли стають дефісами.
static HashSet<string> Anchors(string text) => Regex.Matches(text, @"^#{1,6} +(.+?)\r?$", RegexOptions.Multiline)
    .Select(m => Regex.Replace(Regex.Replace(m.Groups[1].Value.ToLowerInvariant(), @"[^\p{L}\p{N}\- _]", ""), " ", "-")).ToHashSet();
