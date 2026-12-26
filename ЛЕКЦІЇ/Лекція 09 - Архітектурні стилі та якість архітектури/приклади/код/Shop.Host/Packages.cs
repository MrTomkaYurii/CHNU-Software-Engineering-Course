namespace Shop.Host;

using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;

public record PackageRow(string Name, int Nc, int Na, int Ca, int Ce)
{
    public double I => Ca + Ce == 0 ? 0 : (double)Ce / (Ca + Ce);
    public double A => (double)Na / Nc;
    public double D => Math.Abs(A + I - 1);
}

/// <summary>Метрики пакетів Мартіна. Пакет тут дорівнює збірці (assembly), залежності читаємо з байт-коду.</summary>
public class PackageGraph
{
    const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;
    static readonly Dictionary<short, OpCode> codes = typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static).Select(f => (OpCode)f.GetValue(null)!).ToDictionary(o => o.Value);
    private readonly Dictionary<Type, HashSet<Type>> uses = [];
    public IReadOnlyList<string> Packages { get; }
    /// <summary>Ребро A→B: у пакеті A є тип, який знає тип пакета B.</summary>
    public HashSet<(string From, string To)> Edges { get; } = [];

    public PackageGraph(IReadOnlyList<Assembly> parts)
    {
        Packages = [.. parts.Select(Short)];
        foreach (var t in parts.SelectMany(a => a.GetTypes()))
        {
            if (Outer(t) is not { } owner) continue;
            if (!uses.TryGetValue(owner, out var set)) uses[owner] = set = [];
            foreach (var u in Mentioned(t)) if (Outer(u) is { } target && target != owner && parts.Contains(target.Assembly)) set.Add(target);
        }
        foreach (var (from, set) in uses) foreach (var to in set) if (from.Assembly != to.Assembly) Edges.Add((Short(from.Assembly), Short(to.Assembly)));
    }

    public PackageRow Row(string package)
    {
        var inside = uses.Keys.Where(t => Short(t.Assembly) == package).ToList();
        int ce = inside.Count(t => uses[t].Any(u => u.Assembly != t.Assembly));                                           // наші класи, що залежать від чужих
        int ca = uses.Count(p => Short(p.Key.Assembly) != package && p.Value.Any(u => Short(u.Assembly) == package));      // чужі класи, що залежать від наших
        return new PackageRow(package, inside.Count, inside.Count(t => t.IsInterface || t.IsAbstract && !t.IsSealed), ca, ce);
    }

    /// <summary>Перший знайдений цикл залежностей або null.</summary>
    public static string? FindCycle(IEnumerable<(string From, string To)> edges)
    {
        var next = edges.ToLookup(e => e.From, e => e.To);
        string? Visit(string at, List<string> path)
        {
            int k = path.IndexOf(at);
            if (k >= 0) return string.Join(" → ", path.Skip(k).Append(at));
            return next[at].Select(to => Visit(to, [.. path, at])).FirstOrDefault(c => c != null);
        }
        return next.Select(g => Visit(g.Key, [])).FirstOrDefault(c => c != null);
    }

    static string Short(Assembly a) => a.GetName().Name!;
    static Type? Outer(Type t)
    {
        while (t.DeclaringType != null) t = t.DeclaringType;
        return t.IsDefined(typeof(CompilerGeneratedAttribute)) || t.Name.StartsWith('<') || t.Namespace?.StartsWith("Shop") != true ? null : t;
    }

    static IEnumerable<Type> Mentioned(Type t)
    {
        var found = new List<Type?> { t.BaseType }; found.AddRange(t.GetInterfaces());
        found.AddRange(t.GetFields(All).Select(f => f.FieldType));
        foreach (var m in t.GetMethods(All).Cast<MethodBase>().Concat(t.GetConstructors(All)))
        {
            found.AddRange(m.GetParameters().Select(p => p.ParameterType)); if (m is MethodInfo mi) found.Add(mi.ReturnType);
            if (m.GetMethodBody() is { } b) { found.AddRange(b.LocalVariables.Select(v => v.LocalType)); foreach (var x in Read(m, b.GetILAsByteArray()!)) { found.Add(x as Type ?? x.DeclaringType); if (x is MethodInfo g && g.IsGenericMethod) found.AddRange(g.GetGenericArguments()); if (x is FieldInfo f) found.Add(f.FieldType); } }
        }
        return found.Where(x => x != null).SelectMany(x => Open(x!));
    }
    static IEnumerable<Type> Open(Type t)
    {
        while (t.HasElementType) t = t.GetElementType()!;
        return t.IsGenericType ? t.GetGenericArguments().SelectMany(Open).Append(t) : [t];
    }
    static IEnumerable<MemberInfo> Read(MethodBase m, byte[] il)
    {
        var ta = m.DeclaringType!.IsGenericType ? m.DeclaringType.GetGenericArguments() : null; var ma = m.IsGenericMethod ? m.GetGenericArguments() : null;
        for (int i = 0; i < il.Length;)
        {
            short v = il[i++]; if (v == 0xFE) v = (short)(0xFE00 | il[i++]);
            var op = codes[v]; MemberInfo? x = null;
            if (op.OperandType is OperandType.InlineMethod or OperandType.InlineField or OperandType.InlineType or OperandType.InlineTok) x = m.Module.ResolveMember(BitConverter.ToInt32(il, i), ta, ma);
            i += op.OperandType switch { OperandType.InlineNone => 0, OperandType.ShortInlineBrTarget or OperandType.ShortInlineI or OperandType.ShortInlineVar => 1, OperandType.InlineVar => 2, OperandType.InlineI8 or OperandType.InlineR => 8, OperandType.InlineSwitch => 4 + 4 * BitConverter.ToInt32(il, i), _ => 4 };
            if (x != null) yield return x;
        }
    }
}
