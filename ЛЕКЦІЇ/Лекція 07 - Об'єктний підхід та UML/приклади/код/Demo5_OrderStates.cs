namespace Lecture07;

public enum OrderState { Оформлене, Оплачене, Готове, Видане, Скасоване, Повернене }

/// <summary>Автомат станів замовлення: ФВ-4, ФВ-5, ФВ-8, ФВ-9.</summary>
public class Order(string pickupCode, Func<DateTime> now)
{
    private bool paid;                                           // банк може повідомити двічі
    private int attempts;
    private DateTime issuedAt;
    public OrderState State { get; private set; } = OrderState.Оформлене;
    public int Refunds { get; private set; }

    public void Paid()
    {
        if (paid) return;                                        // повтор нічого не змінює
        paid = true;
        if (State == OrderState.Оформлене) State = OrderState.Оплачене;
        else if (State == OrderState.Скасоване) Refunds++;       // оплата після скасування: повернути кошти
    }
    public void Packed() { if (State == OrderState.Готове) return; Require(OrderState.Оплачене); State = OrderState.Готове; }
    public void Issue(string code)
    {
        Require(OrderState.Готове);
        if (attempts >= 3) throw new InvalidOperationException("Спроби вичерпано");
        if (code != pickupCode) { attempts++; return; }          // [код хибний]: петля
        issuedAt = now(); State = OrderState.Видане;
    }
    public void Cancel()
    {
        if (State == OrderState.Скасоване) return;
        Require(OrderState.Оформлене, OrderState.Оплачене, OrderState.Готове);
        if (paid) Refunds++;
        State = OrderState.Скасоване;
    }
    public void Return()
    {
        if (State == OrderState.Повернене) return;
        Require(OrderState.Видане);
        if (now().Date > issuedAt.Date.AddDays(14))              // 14-й день входить повністю
             throw new InvalidOperationException("Минуло понад 14 днів");
        State = OrderState.Повернене;
    }
    private void Require(params OrderState[] allowed)
    { if (!allowed.Contains(State)) throw new InvalidOperationException($"Неможливо у стані {State}"); }
}

static class Demo5
{
    static readonly (string Name, Action<Order> Do)[] Events =
        [("оплачено", o => o.Paid()), ("зібрано", o => o.Packed()), ("видати", o => o.Issue("4821")), ("скасувати", o => o.Cancel()), ("повернути", o => o.Return())];

    static Order In(OrderState s)
    {
        var o = new Order("4821", () => DateTime.Now);
        int steps = s switch { OrderState.Оплачене => 1, OrderState.Готове => 2, OrderState.Видане or OrderState.Повернене => 3, _ => 0 };
        for (int i = 0; i < steps; i++) Events[i].Do(o);
        if (s == OrderState.Скасоване) o.Cancel();
        if (s == OrderState.Повернене) o.Return();
        return o;
    }

    public static void Run()
    {
        Console.WriteLine($"{"стан",-12}" + string.Concat(Events.Select(e => $"{e.Name,-19}")));
        foreach (var s in Enum.GetValues<OrderState>())
        {
            Console.Write($"{s,-12}");
            foreach (var e in Events)
            {
                var o = In(s); int before = o.Refunds; string cell;
                try { e.Do(o); cell = o.State == s ? "=" : o.State.ToString(); if (o.Refunds > before) cell += ", кошти"; }
                catch (InvalidOperationException) { cell = "відмова"; }
                Console.Write($"{cell,-19}");
            }
            Console.WriteLine();
        }
        var x = In(OrderState.Готове);
        for (int i = 0; i < 3; i++) x.Issue("0000");
        try { x.Issue("4821"); } catch (InvalidOperationException e) { Console.WriteLine($"четверта спроба, код уже вірний: {e.Message}. Що далі? Питання до замовника."); }
    }
}
