namespace Demo;

using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;

/// <summary>Метрики Чидамбера–Кемерера, обчислені з байт-коду зібраної програми.</summary>
public class ClassMetrics
{
    const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;
    static readonly Dictionary<short, OpCode> codes = typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static).Select(f => (OpCode)f.GetValue(null)!).ToDictionary(o => o.Value);

    public string Name; public int Wmc, WmcCyclo, Dit, Noc, Cbo, Rfc, Lcom1, Lcom4; public List<string> Parts = [];

    static bool Ours(Type? t) => t?.Namespace is "Shop" or "Before" or "After";
    static bool Generated(MemberInfo m) => m.IsDefined(typeof(CompilerGeneratedAttribute));

    public ClassMetrics(Type type)
    {
        Name = type.Name;
        var methods = type.GetMethods(All).Where(m => !Generated(m)).ToList();
        var used = new HashSet<Type>(); var calls = new HashSet<MethodBase>();
        var touch = methods.ToDictionary(m => m, _ => new HashSet<string>()); var inner = methods.ToDictionary(m => m, _ => new HashSet<MethodBase>());
        foreach (var f in type.GetFields(All)) Use(used, f.FieldType);
        foreach (var body in methods.Cast<MethodBase>().Concat(type.GetConstructors(All)))
        {
            foreach (var p in body.GetParameters()) Use(used, p.ParameterType);
            if (body is MethodInfo mi) Use(used, mi.ReturnType);
            int branches = 0;
            foreach (var (op, member) in Read(body))
            {
                if (op.FlowControl == FlowControl.Cond_Branch) branches++;
                if (member is Type named) Use(used, named);
                if (member is FieldInfo any) { Use(used, any.DeclaringType!); Use(used, any.FieldType); }
                if (member is FieldInfo f && f.DeclaringType == type && body is MethodInfo a) touch[a].Add(Clean(f.Name));
                if (member is MethodBase c)
                {
                    Use(used, c.DeclaringType!);
                    if (!Ours(c.DeclaringType)) continue;
                    bool own = c.DeclaringType == type, auto = Generated(c);
                    if (own && auto && body is MethodInfo b) touch[b].Add(c.Name[4..]);         // властивість = поле
                    else if (own && body is MethodInfo d && c is MethodInfo) inner[d].Add(c);
                    if (!own && !auto) calls.Add(c);
                }
            }
            if (body is MethodInfo) WmcCyclo += branches + 1;
        }
        used.Remove(type);
        Wmc = methods.Count; Cbo = used.Count; Rfc = methods.Count + calls.Count;
        for (var t = type.BaseType; t != null; t = t.BaseType) Dit++;
        Noc = type.Assembly.GetTypes().Count(t => t.BaseType == type);
        int p0 = 0, q = 0;
        for (int i = 0; i < methods.Count; i++) for (int j = i + 1; j < methods.Count; j++) if (touch[methods[i]].Overlaps(touch[methods[j]])) q++; else p0++;
        Lcom1 = Math.Max(p0 - q, 0);
        var left = new HashSet<MethodInfo>(methods);
        while (left.Count > 0)
        {
            var part = new List<MethodInfo>(); var queue = new Queue<MethodInfo>(); queue.Enqueue(left.First()); left.Remove(left.First());
            while (queue.TryDequeue(out var m))
            {
                part.Add(m);
                foreach (var n in left.Where(n => touch[m].Overlaps(touch[n]) || inner[m].Contains(n) || inner[n].Contains(m)).ToList()) { left.Remove(n); queue.Enqueue(n); }
            }
            Lcom4++; Parts.Add(string.Join(", ", part.Select(m => m.Name)));
        }
    }

    static string Clean(string f) => f.StartsWith('<') ? f[1..f.IndexOf('>')] : f;
    static void Use(HashSet<Type> set, Type t)
    {
        if (t.HasElementType) t = t.GetElementType()!;
        if (t.IsGenericType) foreach (var a in t.GetGenericArguments()) Use(set, a);
        if (Ours(t) && !Generated(t)) set.Add(t);
    }

    static IEnumerable<(OpCode, MemberInfo?)> Read(MethodBase m)
    {
        var il = m.GetMethodBody()?.GetILAsByteArray(); if (il == null) yield break;
        for (int i = 0; i < il.Length;)
        {
            short v = il[i++]; if (v == 0xFE) v = (short)(0xFE00 | il[i++]);
            var op = codes[v]; MemberInfo? member = null;
            int size = op.OperandType switch { OperandType.InlineNone => 0, OperandType.ShortInlineBrTarget or OperandType.ShortInlineI or OperandType.ShortInlineVar => 1, OperandType.InlineVar => 2, OperandType.InlineI8 or OperandType.InlineR => 8, OperandType.InlineSwitch => 4 + 4 * BitConverter.ToInt32(il, i), _ => 4 };
            if (op.OperandType is OperandType.InlineMethod or OperandType.InlineField or OperandType.InlineTok or OperandType.InlineType)
                member = m.Module.ResolveMember(BitConverter.ToInt32(il, i), m.DeclaringType!.IsGenericType ? m.DeclaringType.GetGenericArguments() : null, m.IsGenericMethod ? m.GetGenericArguments() : null);
            i += size;
            yield return (op, member);
        }
    }

    public static void Table(params Type[] types)
    {
        Console.WriteLine($"{"клас",-18}{"WMC",5}{"WMC-CC",8}{"DIT",5}{"NOC",5}{"CBO",5}{"RFC",5}{"LCOM1",7}{"LCOM4",7}");
        foreach (var t in types) { var m = new ClassMetrics(t); Console.WriteLine($"{m.Name,-18}{m.Wmc,5}{m.WmcCyclo,8}{m.Dit,5}{m.Noc,5}{m.Cbo,5}{m.Rfc,5}{m.Lcom1,7}{m.Lcom4,7}"); }
    }
}
