namespace Shop.Host;

/// <summary>Крок саги: дія та дія, що скасовує її наслідок.</summary>
public record SagaStep(string Name, Action Do, Action Undo);

/// <summary>Оркестратор: виконує кроки по черзі; після збою скасовує виконані у зворотному порядку.</summary>
public class Saga(params SagaStep[] steps)
{
    public List<string> Log { get; } = [];
    public bool Run()
    {
        var done = new Stack<SagaStep>();
        foreach (var s in steps)
        {
            try { s.Do(); done.Push(s); Log.Add("виконано: " + s.Name); }
            catch (Exception e)
            {
                Log.Add($"збій: {s.Name} ({e.Message})");
                while (done.TryPop(out var d)) { d.Undo(); Log.Add("скасовано: " + d.Name); }
                return false;
            }
        }
        return true;
    }
}

/// <summary>Два «сервіси» зі своїми сховищами. Спільної транзакції між ними немає.</summary>
public class StockService { public int Free = 5; private readonly Dictionary<string, int> held = []; public void Reserve(string o, int n) { if (Free < n) throw new Exception("бракує товару"); if (held.TryAdd(o, n)) Free -= n; } public void Release(string o) { if (held.Remove(o, out int n)) Free += n; } }
public class OrdersService { public readonly Dictionary<string, string> State = []; public bool Down; public void Create(string o) { if (Down) throw new Exception("сервіс замовлень недоступний"); State[o] = "створено"; } public void Cancel(string o) => State[o] = "скасовано"; }
