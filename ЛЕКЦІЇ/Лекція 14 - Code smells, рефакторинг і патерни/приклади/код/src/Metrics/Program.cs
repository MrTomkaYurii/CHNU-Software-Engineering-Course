using System.Runtime.CompilerServices;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

// Метрики з тексту програми, а не з байт-коду: цикломатична складність за Маккейбом, WMC, CBO, LCOM4.
Console.OutputEncoding = System.Text.Encoding.UTF8;
string root = Path.Combine(Path.GetDirectoryName(Here())!, "..", "Steps");
var refs = ((string)AppContext.GetData("TRUSTED_PLATFORM_ASSEMBLIES")!).Split(Path.PathSeparator).Select(p => MetadataReference.CreateFromFile(p));
const string usings = "global using System; global using System.Collections.Generic; global using System.Linq;";
bool details = args.Contains("класи");
Console.WriteLine($"{"крок",-6}{"рядків",8}{"класів",8}{"метод,ряд.",12}{"метод,CC",10}{"сума CC",9} | {"найбільший клас",-16}{"WMC-CC",8}{"CBO",5}{"LCOM4",7}");
foreach (var dir in Directory.GetDirectories(root).Where(d => Path.GetFileName(d).Length == 2).Order())
{
    var trees = Directory.GetFiles(dir, "*.cs").Where(f => !f.EndsWith("Harness.cs")).Append(Path.Combine(root, "Common", "Common.cs")).Select(f => CSharpSyntaxTree.ParseText(File.ReadAllText(f), path: f)).Append(CSharpSyntaxTree.ParseText(usings)).ToList();
    var comp = CSharpCompilation.Create("x", trees, refs, new(OutputKind.DynamicallyLinkedLibrary));
    var classes = trees.Where(t => t.FilePath.Contains(dir)).SelectMany(t => t.GetRoot().DescendantNodes().OfType<TypeDeclarationSyntax>().Select(c => new Cls(c, comp.GetSemanticModel(t)))).ToList();
    int lines = trees.Where(t => t.FilePath.Contains(dir)).Sum(t => t.GetText().Lines.Count(l => l.ToString().Trim() is { Length: > 0 } s && !s.StartsWith("//")));
    var methods = classes.SelectMany(c => c.Methods).ToList();
    var big = classes.MaxBy(c => c.Wmc)!;
    Console.WriteLine($"{Path.GetFileName(dir),-6}{lines,8}{classes.Count,8}{methods.Max(m => m.Lines),12}{methods.Max(m => m.Cc),10}{methods.Sum(m => m.Cc),9} | {big.Name,-16}{big.Wmc,8}{big.Cbo,5}{big.Lcom4,7}");
    if (details) foreach (var c in classes.OrderByDescending(c => c.Wmc)) Console.WriteLine($"        {c.Name,-16} WMC-CC {c.Wmc,3}  CBO {c.Cbo,2}  LCOM4 {c.Lcom4}");
}
static string Here([CallerFilePath] string p = "") => p;

record Method(string Name, int Lines, int Cc, ISymbol? Symbol, HashSet<ISymbol> Touches);

class Cls
{
    public string Name; public List<Method> Methods = []; public int Wmc, Cbo, Lcom4;
    public Cls(TypeDeclarationSyntax c, SemanticModel m)
    {
        Name = c.Identifier.Text; var self = m.GetDeclaredSymbol(c)!;
        foreach (var x in c.Members)
        {
            bool code = x is MethodDeclarationSyntax { Body: not null } or MethodDeclarationSyntax { ExpressionBody: not null } or ConstructorDeclarationSyntax || x is PropertyDeclarationSyntax { ExpressionBody: not null };
            if (!code) continue;
            var touch = new HashSet<ISymbol>(SymbolEqualityComparer.Default);
            foreach (var id in x.DescendantNodes().OfType<IdentifierNameSyntax>()) if (m.GetSymbolInfo(id).Symbol is { } s && SymbolEqualityComparer.Default.Equals(s.ContainingType, self) && s is IFieldSymbol { IsConst: false } or IEventSymbol or IPropertySymbol or IMethodSymbol or IParameterSymbol { ContainingSymbol: IMethodSymbol { MethodKind: MethodKind.Constructor } } && SymbolEqualityComparer.Default.Equals(m.GetSymbolInfo(id).Symbol!.ContainingType, self)) touch.Add(m.GetSymbolInfo(id).Symbol!);
            var span = x.SyntaxTree.GetLineSpan(x.Span);
            Methods.Add(new(x is MethodDeclarationSyntax d ? d.Identifier.Text : "", span.EndLinePosition.Line - span.StartLinePosition.Line + 1, 1 + x.DescendantNodes().Sum(Branch), m.GetDeclaredSymbol(x), touch));
        }
        Wmc = Methods.Sum(x => x.Cc);
        Cbo = c.DescendantNodes().OfType<SimpleNameSyntax>().Select(n => m.GetSymbolInfo(n).Symbol).Select(s => s as INamedTypeSymbol ?? s?.ContainingType).Where(t => t != null && t.Locations.Any(l => l.IsInSource) && !SymbolEqualityComparer.Default.Equals(t.OriginalDefinition, self)).Select(t => t!.OriginalDefinition).Distinct(SymbolEqualityComparer.Default).Count();
        var left = Methods.Where(x => x.Name != "").ToList();
        while (left.Count > 0)
        {
            Lcom4++; var q = new Queue<Method>([left[0]]); left.RemoveAt(0);
            while (q.TryDequeue(out var a)) foreach (var b in left.Where(b => a.Touches.Overlaps(b.Touches) || a.Touches.Contains(b.Symbol!) || b.Touches.Contains(a.Symbol!)).ToList()) { left.Remove(b); q.Enqueue(b); }
        }
    }
    static int Branch(SyntaxNode n) => n switch
    {
        IfStatementSyntax or ForEachStatementSyntax or ForStatementSyntax or WhileStatementSyntax or CaseSwitchLabelSyntax or ConditionalExpressionSyntax or CatchClauseSyntax => 1,
        SwitchExpressionArmSyntax { Pattern: not DiscardPatternSyntax } => 1,
        BinaryExpressionSyntax b when b.Kind() is SyntaxKind.LogicalAndExpression or SyntaxKind.LogicalOrExpression or SyntaxKind.CoalesceExpression => 1,
        _ => 0,
    };
}
