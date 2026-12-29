namespace Shop.Host;

using Shop.Orders; using Shop.Payments;

public static class Tests
{
    static void Same<T>(T want, T got) { if (!EqualityComparer<T>.Default.Equals(want, got)) throw new Exception($"очікували {want}, отримали {got}"); }
    static Payment Pay(string id = "P1", decimal sum = 2199m, bool ok = true) => new(id, sum, ok);

    static readonly (string Name, Action Body)[] all =
    [
        ("А-01  Збій під час запису: ні резерву, ні замовлення, ні події", () => { var w = new World(); w.Db.BeforeCommit = () => throw new IOException("диск"); try { w.Place(); } catch (IOException) { } Same(5, w.Db.FreeStock("A-101")); Same(0, w.Db.OrdersCount); Same(0, w.Db.Waiting); }),
        ("А-02  Два сервери скасовують те саме: товар повернуто один раз", () => { var w = new World(); w.Place(); w.Clock.Skip(1801); int total = 0; Parallel.For(0, 8, _ => Interlocked.Add(ref total, w.Service.CancelExpired())); Same(1, total); Same(5, w.Db.FreeStock("A-101")); Same(2, w.Db.Waiting); }),
        ("А-03  Стара версія рядка не затирає нову", () => { var w = new World(); var n = w.Place(); using var a = w.Db.Begin(); var stale = a.Orders.Find(n)!; w.Service.ConfirmPayment(n, Pay()); a.Orders.Save(stale); try { a.Commit(); throw new Exception("конфлікту не помічено"); } catch (ConcurrencyException) { } }),
        ("А-04  Пошта лежить: замовлення оплачено, лист чекає", () => { var w = new World(); w.Mail.Down = true; var n = w.Place(); Same(PaymentOutcome.Accepted, w.Service.ConfirmPayment(n, Pay())); w.Relay.RunOnce(); Same(0, w.Mail.Letters.Count); w.Mail.Down = false; w.Relay.RunOnce(); Same(1, w.Mail.Letters.Count); Same(0, w.Db.Waiting); }),
        ("А-05  Подію доставлено двічі: лист один", () => { var w = new World(); var n = w.Place(); w.Relay.RunOnce(); w.Service.ConfirmPayment(n, Pay()); w.Relay.CrashBeforeMark = true; w.Relay.RunOnce(); w.Relay.RunOnce(); Same(1, w.Mail.Letters.Count); }),
        ("А-06  Повторний виклик банку не змінює нічого", () => { var w = new World(); var n = w.Place(); w.Service.ConfirmPayment(n, Pay()); Same(PaymentOutcome.Duplicate, w.Service.ConfirmPayment(n, Pay())); Same(2, w.Db.Waiting); }),
        ("А-07  Гроші після скасування повертаємо один раз, навіть без пошти", () => { var w = new World(); var n = w.Place(); w.Clock.Skip(1801); w.Service.CancelExpired(); Same(PaymentOutcome.RefundNeeded, w.Service.ConfirmPayment(n, Pay())); w.Mail.Down = true; w.Relay.RunOnce(); w.Relay.RunOnce(); Same(1, w.Bank.Refunds.Count); }),
        ("А-08  Банк лежить: замовлення є, сторінки оплати немає", () => { var w = new World(); w.Bank.Down = true; var r = w.Service.PlaceOrder(7, World.Olena, World.Goods); Same(true, r.OrderNumber != null); Same(null, r.PaymentPage); }),
        ("А-09  Запобіжник розмикається після трьох відмов", () => { var w = new World(); w.Bank.Down = true; for (int i = 0; i < 5; i++) w.Service.PlaceOrder(7, World.Olena, [new("B-200", "Лампа", 650m, 1)]); Same(3, w.Bank.Calls); Same(BreakerState.Open, w.Breaker.State); }),
        ("А-10  Запобіжник замикається після вдалої спроби", () => { var w = new World(); w.Bank.Down = true; for (int i = 0; i < 3; i++) w.Service.PlaceOrder(7, World.Olena, [new("B-200", "Лампа", 650m, 1)]); w.Bank.Down = false; w.Clock.Skip(31); w.Place(); Same(BreakerState.Closed, w.Breaker.State); }),
        ("А-11  Сага скасовує виконані кроки", () => { var (saga, stock, _) = Demos.OrderSaga(cardAccepted: false); Same(false, saga.Run()); Same(5, stock.Free); }),
        ("А-12  Архітектурні правила виконано", () => Same(0, ArchRules.Check(Demos.Graph().Edges).Count)),
        ("А-13  Банк мовчить під час повернення: вимога чекає й виконується згодом", () => { var w = new World(); var n = w.Place(); w.Clock.Skip(1801); w.Service.CancelExpired(); w.Service.ConfirmPayment(n, Pay()); w.Bank.Down = true; w.Relay.RunOnce(); Same(0, w.Bank.Refunds.Count); Same(1, w.Db.Waiting); w.Bank.Down = false; w.Relay.RunOnce(); w.Relay.RunOnce(); Same(1, w.Bank.Refunds.Count); Same(0, w.Db.Waiting); }),
    ];

    public static int Run()
    {
        int ok = 0;
        foreach (var (name, body) in all) try { body(); ok++; Console.WriteLine("  + " + name); } catch (Exception e) { Console.WriteLine($"  - {name}: {e.Message}"); }
        Console.WriteLine($"Пройдено {ok} з {all.Length}");
        return all.Length - ok;
    }
}
