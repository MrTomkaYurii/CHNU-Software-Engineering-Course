namespace Lecture11;

public enum S { Оформлене, Оплачене, Готове, Видане, Скасоване, Повернене }
public enum E { оплачено, зібрано, видати, скасувати, повернути }

/// <summary>Автомат замовлення з лекції 7, скорочений до станів. Помилку можна ввімкнути.</summary>
public class OrderMachine(bool lateRefundBug = false)
{
    public S State { get; private set; } = S.Оформлене;
    public int Refunds { get; private set; }
    bool paid;
    /// <returns>false, якщо подію відхилено</returns>
    public bool Fire(E e)
    {
        switch (State, e)
        {
            case (S.Оформлене, E.оплачено): paid = true; State = S.Оплачене; return true;
            case (S.Скасоване, E.оплачено): if (!paid && !lateRefundBug) Refunds++; paid = true; return true;    // ФВ-5.4
            case (_, E.оплачено): return true;                                                                   // банк повторив
            case (S.Оплачене, E.зібрано): State = S.Готове; return true;
            case (S.Готове, E.зібрано): return true;
            case (S.Готове, E.видати): State = S.Видане; return true;
            case (S.Оформлене or S.Оплачене or S.Готове, E.скасувати): if (paid) Refunds++; State = S.Скасоване; return true;
            case (S.Скасоване, E.скасувати): return true;
            case (S.Видане, E.повернути): Refunds++; State = S.Повернене; return true;
            case (S.Повернене, E.повернути): return true;
            default: return false;
        }
    }
}

static class States
{
    static readonly Dictionary<S, E[]> Way = new()
    {
        [S.Оформлене] = [], [S.Оплачене] = [E.оплачено], [S.Готове] = [E.оплачено, E.зібрано], [S.Видане] = [E.оплачено, E.зібрано, E.видати],
        [S.Скасоване] = [E.скасувати], [S.Повернене] = [E.оплачено, E.зібрано, E.видати, E.повернути],
    };
    public static readonly (string Name, E[][] Paths)[] Levels =
    [
        ("усі стани", [[E.оплачено, E.зібрано, E.видати, E.повернути], [E.скасувати]]),
        ("усі переходи", [[E.оплачено, E.зібрано, E.видати, E.повернути], [E.скасувати], [E.оплачено, E.скасувати], [E.оплачено, E.зібрано, E.скасувати]]),
        ("усі клітинки", [.. AllCells()]),
    ];
    static IEnumerable<E[]> AllCells() { foreach (var s in Enum.GetValues<S>()) foreach (var e in Enum.GetValues<E>()) yield return [.. Way[s], e]; }

    public static (int States, int Moves, int Cells) Cover(E[][] paths)
    {
        var st = new HashSet<S>(); var mv = new HashSet<(S, S)>(); var cells = new HashSet<(S, E)>();
        foreach (var p in paths)
        {
            var m = new OrderMachine(); st.Add(m.State);
            foreach (var e in p) { var from = m.State; cells.Add((from, e)); m.Fire(e); st.Add(m.State); if (from != m.State) mv.Add((from, m.State)); }
        }
        return (st.Count, mv.Count, cells.Count);
    }
    public static bool Finds(E[][] paths) => paths.Any(p =>
    {
        var good = new OrderMachine(); var bad = new OrderMachine(lateRefundBug: true);
        return p.Any(e => good.Fire(e) != bad.Fire(e) | good.State != bad.State | good.Refunds != bad.Refunds);
    });
    public static void Run()
    {
        Console.WriteLine("рівень          сценаріїв   станів (6)  переходів (7)  клітинок (30)   помилку з пізньою оплатою");
        foreach (var (name, paths) in Levels) { var c = Cover(paths); Console.WriteLine($"{name,-14} {paths.Length,9} {c.States,11} {c.Moves,14} {c.Cells,14}   {(Finds(paths) ? "знайдено" : "пропущено")}"); }
    }
}
