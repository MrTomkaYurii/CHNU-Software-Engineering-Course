namespace Shop.Host;

using System.Diagnostics; using System.Net; using System.Text;
using Shop.Orders;

public static class Demos
{
    static void P(string s = "") => Console.WriteLine(s);

    public static void HalfDone()
    {
        P("Спосіб 1. Резерв і замовлення записуємо окремо, збій між ними");
        int free = 5; var orders = new List<string>();
        try { free -= 1; P($"  резерв записано, вільно {free}"); throw new IOException("сервер перезапустився"); }
        catch (IOException e) { P("  ЗБІЙ: " + e.Message); }
        P($"  підсумок: вільно {free}, замовлень {orders.Count}. Одна одиниця зникла з продажу");
        P(); P("Спосіб 2. Одна транзакція на резерв, замовлення та подію");
        var w = new World(); w.Db.BeforeCommit = () => throw new IOException("сервер перезапустився");
        P($"  до: вільно {w.Db.FreeStock("A-101")}, замовлень {w.Db.OrdersCount}");
        try { w.Place(); } catch (IOException e) { P("  ЗБІЙ: " + e.Message); }
        P($"  підсумок: вільно {w.Db.FreeStock("A-101")}, замовлень {w.Db.OrdersCount}, подій у черзі {w.Db.Waiting}");
    }

    public static void TwoServers()
    {
        P("Спосіб 1. Обидва сервери прочитали «неоплачено» й обидва повернули товар");
        int free = 4; string a = "неоплачено", b = "неоплачено";
        if (a == "неоплачено") { free++; P($"  сервер А: скасовано, вільно {free}"); }
        if (b == "неоплачено") { free++; P($"  сервер Б: скасовано, вільно {free}   <- на полиці лише 5"); }
        P(); P("Спосіб 2. Версія рядка: запис дозволено, якщо версія та сама");
        var w = new World(); var n = w.Place(); w.Clock.Skip(1801);
        using var ta = w.Db.Begin(); using var tb = w.Db.Begin();
        foreach (var (name, tx) in new[] { ("А", ta), ("Б", tb) })
        {
            var o = tx.Orders.Find(n)!; o.Expire(w.Clock.Now); tx.Orders.Save(o); tx.Stock.Release(n);
            P($"  сервер {name}: прочитав версію {o.Version}, готує скасування");
        }
        foreach (var (name, tx) in new[] { ("А", ta), ("Б", tb) })
            try { tx.Commit(); P($"  сервер {name}: записано, вільно {w.Db.FreeStock("A-101")}"); }
            catch (ConcurrencyException e) { P($"  сервер {name}: ВІДХИЛЕНО. {e.Message}"); }
        P($"  підсумок: вільно {w.Db.FreeStock("A-101")}");
    }

    public static void Outbox()
    {
        var w = new World(); var n = w.Place(); w.Relay.RunOnce(); w.Mail.Down = true;
        P("Пошта лежить. Банк підтвердив оплату: " + w.Service.ConfirmPayment(n, new Payment("P1", 2199m, true)));
        for (int i = 1; i <= 2; i++) { w.Relay.RunOnce(); P($"  спроба {i}: листів {w.Mail.Letters.Count}, у таблиці чекає {w.Db.Waiting}"); }
        w.Mail.Down = false; w.Relay.CrashBeforeMark = true; w.Relay.RunOnce();
        P($"Пошта ожила, лист пішов, але сервер упав до позначки «надіслано»: листів {w.Mail.Letters.Count}, чекає {w.Db.Waiting}");
        w.Relay.RunOnce();
        P($"  повторне доставлення: листів {w.Mail.Letters.Count}, чекає {w.Db.Waiting}. Отримувач упізнав подію за Id");
        P("  лист: " + w.Mail.Letters[0]);
    }

    public static (Saga, StockService, OrdersService) OrderSaga(bool cardAccepted)
    {
        var stock = new StockService(); var orders = new OrdersService(); const string o = "З-0001";
        return (new Saga(
            new("створити замовлення", () => orders.Create(o), () => orders.Cancel(o)),
            new("зарезервувати товар", () => stock.Reserve(o, 1), () => stock.Release(o)),
            new("списати кошти", () => { if (!cardAccepted) throw new Exception("банк відмовив"); }, () => { })), stock, orders);
    }

    public static void RunSaga()
    {
        foreach (var ok in new[] { true, false })
        {
            var (saga, stock, orders) = OrderSaga(ok);
            P(ok ? "Усе гаразд" : "Банк відмовив на третьому кроці"); saga.Run();
            foreach (var l in saga.Log) P("  " + l);
            P($"  підсумок: вільно {stock.Free}, замовлення {orders.State["З-0001"]}"); P();
        }
    }

    public static void Breaker()
    {
        var w = new World(); w.Bank.Down = true; w.Db.SetStock("B-200", 100);
        P("  час       запит  до банку дійшло  запобіжник  покупець бачить");
        for (int i = 1; i <= 9; i++)
        {
            if (i == 7) w.Bank.Down = false;
            var r = w.Service.PlaceOrder(7, World.Olena, [new("B-200", "Лампа", 650m, 1)]);
            P($"  {w.Clock.Now:HH:mm:ss}  {i,5}  {w.Bank.Calls,15}  {w.Breaker.State,-10}  {(r.PaymentPage == null ? "«оплата тимчасово недоступна»" : "сторінка банку")}");
            w.Clock.Skip(i == 5 ? 30 : i == 6 ? 31 : 2);
        }
    }

    public static void CallPrice()
    {
        var catalog = new Shop.Catalog.CatalogSearch(new Shop.Data.ProductTable());
        const int n = 2_000_000; decimal sum = 0;
        for (int i = 0; i < 200_000; i++) sum += catalog.BySku("B-200")!.Price;                    // розігрів
        var t = Stopwatch.StartNew(); for (int i = 0; i < n; i++) sum += catalog.BySku("B-200")!.Price;
        double inside = t.Elapsed.TotalMicroseconds / n;

        using var server = new HttpListener(); server.Prefixes.Add("http://localhost:18099/"); server.Start();
        var loop = Task.Run(async () =>
        {
            try { while (true) { var c = await server.GetContextAsync(); var body = Encoding.UTF8.GetBytes(System.Text.Json.JsonSerializer.Serialize(catalog.BySku(c.Request.QueryString["sku"]!))); c.Response.ContentType = "application/json"; c.Response.ContentLength64 = body.Length; await c.Response.OutputStream.WriteAsync(body); c.Response.Close(); } }
            catch (Exception e) when (e is HttpListenerException or ObjectDisposedException) { }
        });
        using var http = new HttpClient(); const string url = "http://localhost:18099/?sku=B-200";
        for (int i = 0; i < 300; i++) _ = http.GetStringAsync(url).Result;
        var times = new double[2000];
        for (int i = 0; i < times.Length; i++) { t.Restart(); sum += System.Text.Json.JsonSerializer.Deserialize<Shop.Catalog.Product>(http.GetStringAsync(url).Result)!.Price; times[i] = t.Elapsed.TotalMicroseconds; }
        server.Stop(); loop.Wait(); Array.Sort(times);
        P($"  виклик методу в тому самому процесі   {inside,10:0.000} мкс");
        P($"  HTTP на цьому ж комп'ютері, медіана   {times[1000],10:0.0} мкс   у {times[1000] / inside:0} разів довше");
        P($"  HTTP на цьому ж комп'ютері, 99 %      {times[1980],10:0.0} мкс");
        P("  Між різними машинами додається ще час мережі.");
    }

    public static PackageGraph Graph() => new([typeof(Order).Assembly, typeof(Shop.Catalog.Product).Assembly, typeof(Shop.Data.Database).Assembly, typeof(Shop.Payments.CircuitBreaker).Assembly, typeof(Shop.Notifications.MailHandler).Assembly, typeof(World).Assembly]);

    public static void Metrics()
    {
        var g = Graph();
        P("  Пакет                 Nc  Na  Ca  Ce     I     A     D");
        foreach (var r in g.Packages.Select(g.Row)) P($"  {r.Name,-20} {r.Nc,3} {r.Na,3} {r.Ca,3} {r.Ce,3}  {r.I,4:0.00}  {r.A,4:0.00}  {r.D,4:0.00}");
        P(); P("  Залежності:"); foreach (var e in g.Edges.GroupBy(e => e.From)) P($"  {e.Key} → {string.Join(", ", e.Select(x => x.To).Order())}");
    }

    public static void Rules()
    {
        var edges = Graph().Edges; var bad = ArchRules.Check(edges);
        P(bad.Count == 0 ? "Поточний код: усі чотири правила виконано" : string.Join("\n", bad));
        P(); P("Уявімо, що ядро напряму викликало банк: додаємо до графа ребро Shop.Orders → Shop.Payments");
        foreach (var b in ArchRules.Check([.. edges, ("Shop.Orders", "Shop.Payments")])) P("  ПОРУШЕНО " + b);
    }
}
