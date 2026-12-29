namespace Lecture07;

/// <summary>Перелічує всі порядки подій, які дозволяє діаграма послідовності.</summary>
static class Demo6
{
    static IEnumerable<string[]> Traces(string[] events, (string Before, string After)[] order)
    {
        if (events.Length == 0) { yield return []; yield break; }
        foreach (var e in events.Where(e => !order.Any(o => o.After == e && events.Contains(o.Before))))
            foreach (var rest in Traces(events.Where(x => x != e).ToArray(), order))
                yield return [e, .. rest];
    }
    static void Print(string title, params (string, string)[] order)
    {
        var all = Traces(["!m1", "?m1", "!m2", "?m2"], order).ToList();
        Console.WriteLine($"{title}: слідів {all.Count}");
        foreach (var t in all) Console.WriteLine("   " + string.Join("  ", t));
    }
    public static void Run()
    {
        Print("А->Б m1, В->Б m2 (рисунок у 5.1)", ("!m1", "?m1"), ("!m2", "?m2"), ("?m1", "?m2"));
        Print("А->Б m1, В->Г m2 (запитання 18)", ("!m1", "?m1"), ("!m2", "?m2"));
        Print("А->Б m1, Б->В m2 (є ланцюжок)", ("!m1", "?m1"), ("?m1", "!m2"), ("!m2", "?m2"));
    }
}
