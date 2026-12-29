#:property PublishAot=false
// Ліцензії всіх пакетів проєкту разом із непрямими:  dotnet run licenses.cs -- <проєкт.csproj>
// Код виходу 1, якщо є пакет, про який треба спитати: так перевірка зупинить конвеєр.
using System.Diagnostics;
using System.Text.Json;
using System.Xml.Linq;

Console.OutputEncoding = System.Text.Encoding.UTF8;
string[] allowed = ["MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "PostgreSQL"];      // рішення команди: docs/adr/0007
string cache = Dotnet("nuget locals global-packages --list").Split(':', 2)[1].Trim();
Dotnet($"restore \"{args[0]}\"");
var packages = JsonDocument.Parse(Dotnet($"list \"{args[0]}\" package --include-transitive --format json")).RootElement
    .GetProperty("projects").EnumerateArray().Where(p => p.TryGetProperty("frameworks", out _)).SelectMany(p => p.GetProperty("frameworks").EnumerateArray())
    .SelectMany(f => new[] { "topLevelPackages", "transitivePackages" }.SelectMany(kind => f.TryGetProperty(kind, out var list) ? list.EnumerateArray().Select(p => (Direct: kind[0] == 't' && kind[1] == 'o', Id: p.GetProperty("id").GetString()!, Version: p.GetProperty("resolvedVersion").GetString()!)) : []))
    .Distinct().Select(p => (p.Direct, p.Id, p.Version, License: License(p.Id, p.Version))).ToList();

foreach (var group in packages.GroupBy(p => p.License).OrderByDescending(g => g.Count()))
    Console.WriteLine($"{group.Count(),4}  {group.Key}");
var ask = packages.Where(p => !allowed.Contains(p.License)).ToList();
Console.WriteLine($"\nУсього пакетів: {packages.Count}, з них названо в проєкті: {packages.Count(p => p.Direct)}. Спитати треба про: {ask.Count}");
foreach (var p in ask) Console.WriteLine($"  {p.Id} {p.Version}: {p.License}");
return ask.Count == 0 ? 0 : 1;

string License(string id, string version)
{
    var spec = Path.Combine(cache, id.ToLowerInvariant(), version.ToLowerInvariant(), id.ToLowerInvariant() + ".nuspec");
    var meta = XDocument.Load(spec).Root!.Elements().First(e => e.Name.LocalName == "metadata");
    var license = meta.Elements().FirstOrDefault(e => e.Name.LocalName == "license");
    if (license?.Attribute("type")?.Value == "expression") return license.Value;
    if (license != null) return $"власний текст у пакеті ({license.Value})";
    return meta.Elements().FirstOrDefault(e => e.Name.LocalName == "licenseUrl")?.Value ?? "не вказано";
}
static string Dotnet(string arguments)
{
    using var run = Process.Start(new ProcessStartInfo("dotnet", arguments) { RedirectStandardOutput = true, StandardOutputEncoding = System.Text.Encoding.UTF8 })!;
    var text = run.StandardOutput.ReadToEnd(); run.WaitForExit();
    return run.ExitCode == 0 ? text : throw new InvalidOperationException(text);
}
