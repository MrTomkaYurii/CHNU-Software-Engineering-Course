#:package Microsoft.CodeAnalysis.CSharp@5.0.0
#:property PublishAot=false
// Індекс супроводжуваності за формулою Visual Studio для кожного методу в теці:
//   dotnet run maintainability.cs -- "<тека з .cs>" ["<друга тека>"]
// Обсяг Голстеда рахуємо за текстом програми, а Visual Studio за скомпільованим кодом, тому числа трохи різняться.
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

Console.OutputEncoding = System.Text.Encoding.UTF8;
foreach (var folder in args)
{
    var methods = Directory.GetFiles(folder, "*.cs").Where(f => !f.EndsWith("Harness.cs"))
        .SelectMany(f => CSharpSyntaxTree.ParseText(File.ReadAllText(f)).GetRoot().DescendantNodes().OfType<MethodDeclarationSyntax>())
        .Where(m => m.Body != null || m.ExpressionBody != null).Select(Measure).OrderBy(m => m.Index).ToList();
    Console.WriteLine($"{Path.GetFileName(folder.TrimEnd('/', '\\'))}: методів {methods.Count}, середній індекс {methods.Average(m => m.Index):0}, найгірший {methods[0].Index:0}");
    foreach (var m in methods.Take(3))
        Console.WriteLine($"   {m.Name,-18} індекс {m.Index,3:0}   рядків {m.Lines,3}   складність {m.Complexity,2}   обсяг {m.Volume,5:0}");
}

static (string Name, int Lines, int Complexity, double Volume, double Index) Measure(MethodDeclarationSyntax method)
{
    var body = (SyntaxNode?)method.Body ?? method.ExpressionBody!;
    var tokens = body.DescendantTokens().ToList();
    var operands = tokens.Where(t => t.IsKind(SyntaxKind.IdentifierToken) || t.Value is not null and not true && t.IsKind(SyntaxKind.NumericLiteralToken) || t.IsKind(SyntaxKind.StringLiteralToken) || t.IsKind(SyntaxKind.InterpolatedStringTextToken)).Select(t => t.Text).ToList();
    var operators = tokens.Select(t => t.Text).ToList(); foreach (var o in operands) operators.Remove(o);
    double volume = Math.Max(1, tokens.Count * Math.Log2(Math.Max(2, operands.Distinct().Count() + operators.Distinct().Count())));
    int complexity = 1 + body.DescendantNodes().Count(n => n is IfStatementSyntax or ForEachStatementSyntax or ForStatementSyntax or WhileStatementSyntax
        or CaseSwitchLabelSyntax or ConditionalExpressionSyntax or CatchClauseSyntax or SwitchExpressionArmSyntax { Pattern: not DiscardPatternSyntax }
        || n is BinaryExpressionSyntax b && b.Kind() is SyntaxKind.LogicalAndExpression or SyntaxKind.LogicalOrExpression);
    int lines = Math.Max(1, body.ToString().Split('\n').Count(l => l.Trim() is { Length: > 1 } s && !s.StartsWith("//")));
    double index = Math.Max(0, (171 - 5.2 * Math.Log(volume) - 0.23 * complexity - 16.2 * Math.Log(lines)) * 100 / 171);
    return (method.Identifier.Text, lines, complexity, volume, index);
}
