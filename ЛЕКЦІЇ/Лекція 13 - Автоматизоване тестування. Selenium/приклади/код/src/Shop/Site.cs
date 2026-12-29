using System.Collections.Concurrent;

namespace Shop;

public record Product(string Sku, string Name, decimal Price, string Category);
public record Line(string Sku, int Quantity);
public record NewOrder(string Phone, int StoreId, string Payment, bool Gift);
public record PlacedOrder(string Number, string Phone, string State, decimal Total);
public record Login(string Email, string Password);

/// <summary>Усе, що пам'ятаємо про одного відвідувача. Ключем є cookie sid, тому тести не заважають один одному.</summary>
public class Visitor
{
    public string? Email;
    public readonly Dictionary<string, int> Cart = [];
    public readonly List<PlacedOrder> Orders = [];
}

/// <summary>Навчальна крамниця «Система замовлень»: сторінки без каркасів і кілька адрес API.</summary>
public static class Site
{
    private static readonly Product[] Products =
    [
        new("TEA", "Чай", 200m, "drinks"), new("COFFEE", "Кава", 350m, "drinks"), new("CUP", "Чашка", 150m, "dishes"),
        new("POT", "Чайник", 1_200m, "dishes"), new("SET", "Сервіз", 5_000m, "dishes")
    ];

    public static WebApplication Build(string[] args)
    {
        var app = WebApplication.CreateBuilder(args).Build();
        var visitors = new ConcurrentDictionary<string, Visitor>();
        var random = new Random();
        int number = 1000;

        Visitor Me(HttpContext c)
        {
            var sid = c.Request.Cookies["sid"];
            if (sid is null) c.Response.Cookies.Append("sid", sid = Guid.NewGuid().ToString("N"));
            return visitors.GetOrAdd(sid, _ => new Visitor());
        }
        decimal Total(Visitor v)
        {
            var sum = v.Cart.Sum(l => l.Value * Products.First(p => p.Sku == l.Key).Price);
            return Math.Round(sum * (sum >= 10_000 ? 0.90m : sum >= 5_000 ? 0.95m : 1m), 2, MidpointRounding.AwayFromZero);
        }
        IResult Page(HttpContext c, string name)
        {
            Me(c);
            c.Response.Headers.CacheControl = "no-store";
            return Results.Content(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "site", name)), "text/html; charset=utf-8");
        }

        app.MapGet("/", (HttpContext c) => Page(c, "catalog.html"));
        foreach (var p in new[] { "cart", "login", "orders", "help", "bank" })
            app.MapGet("/" + p, (HttpContext c) => Page(c, p + ".html"));
        app.MapGet("/site.css", () => Results.Text(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "site", "site.css")), "text/css"));
        app.MapGet("/site.js", () => Results.Text(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "site", "site.js")), "text/javascript"));

        app.MapGet("/favicon.ico", () => Results.NoContent());                     // інакше в консолі кожного браузера буде 404

        // delay=300 затримує відповідь рівно на стільки, delay=100-1500 випадково в цих межах
        app.MapGet("/api/products", async (string? delay) =>
        {
            var d = (delay ?? "150").Split('-').Select(int.Parse).ToArray();
            await Task.Delay(d.Length == 1 ? d[0] : random.Next(d[0], d[1]));
            return Products;
        });
        app.MapPost("/api/login", (Login l, HttpContext c) =>
        {
            if (l.Password != "correct-horse") return Results.Unauthorized();
            Me(c).Email = l.Email;
            return Results.Ok();
        });
        app.MapGet("/api/cart", (HttpContext c) =>
        {
            var v = Me(c);
            return new
            {
                v.Email, Total = Total(v),
                Lines = v.Cart.Select(l => new { l.Key, Products.First(p => p.Sku == l.Key).Name, Products.First(p => p.Sku == l.Key).Price, Quantity = l.Value })
            };
        });
        app.MapPost("/api/cart", (Line l, HttpContext c) =>
        {
            var cart = Me(c).Cart;
            if (l.Quantity == 0) cart.Remove(l.Sku); else cart[l.Sku] = l.Quantity;
        });
        app.MapPost("/api/cart/add/{sku}", (string sku, HttpContext c) =>
        {
            var cart = Me(c).Cart;
            cart[sku] = cart.GetValueOrDefault(sku) + 1;
        });
        app.MapPost("/api/orders", (NewOrder o, HttpContext c) =>
        {
            var v = Me(c);
            if (!System.Text.RegularExpressions.Regex.IsMatch(o.Phone, @"^\+380\d{9}$"))
                return Results.BadRequest(new { error = "Телефон у форматі +380XXXXXXXXX" });
            if (v.Cart.Count == 0) return Results.BadRequest(new { error = "Кошик порожній" });
            var placed = new PlacedOrder("A-" + Interlocked.Increment(ref number), o.Phone, o.Payment == "card" ? "Оплачене" : "Оформлене", Total(v));
            v.Orders.Add(placed); v.Cart.Clear();
            return Results.Ok(placed);
        });
        app.MapGet("/api/orders", (HttpContext c) => Me(c).Orders);
        app.MapDelete("/api/orders/{n}", (string n, HttpContext c) =>
        {
            var orders = Me(c).Orders;
            int i = orders.FindIndex(o => o.Number == n);
            if (i < 0) return Results.NotFound();
            orders[i] = orders[i] with { State = "Скасоване" };
            return Results.NoContent();
        });
        return app;
    }
}
