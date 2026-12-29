namespace Demo;

using Shop;

/// <summary>Перевірки без сторонніх бібліотек. Як це роблять у xUnit, покаже лекція 12.</summary>
public static class Tests
{
    static void Same<T>(T expected, T actual, string what) { if (!Equals(expected, actual)) throw new Exception($"{what}: чекали {expected}, маємо {actual}"); }
    static void Throws<E>(Action a) where E : Exception { try { a(); } catch (E) { return; } throw new Exception("Чекали " + typeof(E).Name); }

    static readonly (string Id, string Req, string Title, Action Do)[] all =
    [
        ("Т-07", "ФВ-4.1", "Ціну зафіксовано, зміна в каталозі не впливає", () => { var w = new World(); var r = w.Place(); w.Carts.Data["к1"] = [new("ЧАЙ-01", "Чай", 999m, 1)]; Same(551m, w.Orders.Find(r.OrderNumber!)!.Total(), "сума"); }),
        ("Т-08", "ФВ-4.2", "Товар зарезервовано на 30 хвилин", () => { var w = new World(); var r = w.Place(); Same(3, w.Stock.Left(3, "ЧАЙ-01"), "залишок"); Same(w.Clock.Now.AddMinutes(30), w.Orders.Find(r.OrderNumber!)!.ReservedUntil, "строк"); }),
        ("Т-09", "ФВ-4.3", "Без оплати 30 хвилин: скасовано, резерв знято", () => { var w = new World(); var r = w.Place(); w.Clock.Now = w.Clock.Now.AddMinutes(30); Same(1, w.Service.CancelExpired(), "скасовано"); Same(OrderState.Cancelled, w.Orders.Find(r.OrderNumber!)!.State, "стан"); Same(5, w.Stock.Left(3, "ЧАЙ-01"), "залишок"); Same(2, w.Carts.Lines("к1").Count, "кошик збережено"); }),
        ("Т-10", "ФВ-4.4", "Бракує товару: замовлення не створено", () => { var w = new World(); w.Stock.Free[(3, "КАВА-07")] = 0; var r = w.Place(); Same(null, r.OrderNumber, "номер"); Same(0, r.Shortages[0].Available, "є"); Same(0, w.Orders.Unpaid().Count, "замовлень"); Same(5, w.Stock.Left(3, "ЧАЙ-01"), "чай не зачеплено"); }),
        ("Т-11", "ФВ-5", "Оплату підтверджено: стан і код", () => { var w = new World(); var n = w.Place().OrderNumber!; Same(PaymentOutcome.Accepted, w.Service.ConfirmPayment(n, w.Pay("оп-1", true)), "підсумок"); Same(OrderState.Paid, w.Orders.Find(n)!.State, "стан"); Same("4821", w.Orders.Find(n)!.PickupCode, "код"); }),
        ("Т-12", "ФВ-5.2", "Банк відмовив: резерв діє, можна ще раз", () => { var w = new World(); var n = w.Place().OrderNumber!; Same(PaymentOutcome.Rejected, w.Service.ConfirmPayment(n, w.Pay("оп-1", false)), "підсумок"); Same(OrderState.Placed, w.Orders.Find(n)!.State, "стан"); Same(null, w.Orders.Find(n)!.PickupCode, "код"); Same(3, w.Stock.Left(3, "ЧАЙ-01"), "резерв"); w.Service.RetryPayment(n); Same(PaymentOutcome.Accepted, w.Service.ConfirmPayment(n, w.Pay("оп-2", true)), "друга спроба"); }),
        ("Т-13", "ФВ-5.4", "Оплата після скасування: кошти повернено", () => { var w = new World(); var n = w.Place().OrderNumber!; w.Clock.Now = w.Clock.Now.AddMinutes(31); w.Service.CancelExpired(); Same(PaymentOutcome.RefundNeeded, w.Service.ConfirmPayment(n, w.Pay("оп-1", true)), "підсумок"); Same("оп-1", w.Bank.Refunds.Single(), "повернення"); }),
        ("Т-15", "ВВ-3", "Банк повідомив двічі: другий раз нічого не змінює", () => { var w = new World(); var n = w.Place().OrderNumber!; w.Service.ConfirmPayment(n, w.Pay("оп-1", true)); Same(PaymentOutcome.Duplicate, w.Service.ConfirmPayment(n, w.Pay("оп-1", true)), "повтор"); Same(1, w.Mail.Sent.Count, "листів"); Same(0, w.Bank.Refunds.Count, "повернень"); }),
        ("Т-16", "ФВ-8.1", "Код зайнято: береться інший", () => { var w = new World("4821", "4821", "0007"); w.Stock.Free[(3, "КАВА-07")] = 9; var a = w.Place().OrderNumber!; w.Service.ConfirmPayment(a, w.Pay("оп-1", true)); w.Carts.Data["к1"] = [new("ЧАЙ-01", "Чай", 120.50m, 1)]; var b = w.Place().OrderNumber!; w.Service.ConfirmPayment(b, w.Pay("оп-2", true, 120.50m)); Same("0007", w.Orders.Find(b)!.PickupCode, "код"); }),
        ("Т-17", "ФВ-3", "Порожній кошик не оформлюється", () => { var w = new World(); Throws<InvalidOperationException>(() => w.Service.PlaceOrder("немає", 3, World.Olena)); }),
        ("Т-18", "ВВ-2, 3а", "Хибний телефон: до служби не доходить", () => { var w = new World(); Same("Виправте номер телефону", w.Controller.Submit(new("к1", 3, "Олена", "050", "o@example.com")), "відповідь"); Same(5, w.Stock.Left(3, "ЧАЙ-01"), "залишок"); }),
        ("Т-19", "ФВ-5", "Сума не збігається: оплату не зараховано", () => { var w = new World(); var n = w.Place().OrderNumber!; Same(PaymentOutcome.RefundNeeded, w.Service.ConfirmPayment(n, w.Pay("оп-1", true, 1m)), "підсумок"); Same(OrderState.Placed, w.Orders.Find(n)!.State, "стан"); }),
        ("Т-20", "ФВ-5.2", "Відмова після скасування: про резерв не пишемо", () => { var w = new World(); var n = w.Place().OrderNumber!; w.Clock.Now = w.Clock.Now.AddMinutes(31); w.Service.CancelExpired(); w.Service.ConfirmPayment(n, w.Pay("оп-1", false)); Same(1, w.Mail.Sent.Count, "лише лист про скасування"); }),
        ("Т-21", "ФВ-5.1", "Банкові передано номер замовлення й суму", () => { var w = new World(); var n = w.Place().OrderNumber!; Same((n, 551m), w.Bank.Started.Single(), "передано"); }),
    ];

    public static void Run()
    {
        int ok = 0;
        foreach (var (id, req, title, go) in all)
        {
            try { go(); ok++; Console.WriteLine($"  + {id}  {req,-9} {title}"); }
            catch (Exception e) { Console.WriteLine($"  - {id}  {req,-9} {title}: {e.Message}"); }
        }
        Console.WriteLine($"Пройдено {ok} з {all.Length}");
    }
}
