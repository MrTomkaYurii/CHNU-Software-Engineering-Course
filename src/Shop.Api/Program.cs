using Shop.Core;

var builder = WebApplication.CreateBuilder(args);

// Усі налаштування приходять ззовні: змінні середовища ConnectionStrings__Shop, Broker__Url, Shop__Version, Shop__Greeting.
var settings = builder.Configuration;
var database = new Database(settings.GetConnectionString("Shop") ?? throw new InvalidOperationException("Не задано ConnectionStrings__Shop"));
var broker = new Broker(settings["Broker:Url"] ?? throw new InvalidOperationException("Не задано Broker__Url"));
var version = settings["Shop:Version"] ?? "1.0";

var app = builder.Build();

// Версія в кожній відповіді: під час поступового розгортання видно, хто відповів.
// Shop__FailRate робить частину відповідей помилковими: так перевіряємо, чи помітить це канарка.
var failRate = settings.GetValue("Shop:FailRate", 0.0);
app.Use(async (context, next) =>
{
    context.Response.Headers["X-Version"] = version;
    if (Random.Shared.NextDouble() < failRate && !context.Request.Path.StartsWithSegments("/health")) context.Response.StatusCode = 500;
    else await next();
});

app.MapGet("/", () => new { version, host = Environment.MachineName, greeting = settings["Shop:Greeting"] ?? "Вітаємо в крамниці" });
app.MapGet("/catalog", () => database.CatalogAsync());
app.MapGet("/price", (decimal price, int quantity) => new { total = Pricing.Total(price, quantity) });

app.MapPost("/orders", async (OrderRequest request) =>
{
    if (await database.AddOrderAsync(request) is not { } id) return Results.BadRequest("Немає такого товару");
    await broker.PublishAsync(id);
    return Results.Created($"/orders/{id}", new { id, status = "нове" });
});
app.MapGet("/orders/{id:int}", async (int id) => await database.FindOrderAsync(id) is { } o ? Results.Ok(o) : Results.NotFound());

// Проби. Перша каже «процес живий», друга «можна надсилати запити».
app.MapGet("/health/live", () => "живий");
app.MapGet("/health/ready", async (CancellationToken stop) =>
    await database.IsAliveAsync(stop) && await broker.IsAliveAsync() ? Results.Ok("готовий") : Results.StatusCode(503));

await PrepareAsync();
app.Run();

// База може стартувати пізніше за нас, тож кілька разів пробуємо.
async Task PrepareAsync()
{
    for (int attempt = 1; ; attempt++)
        try { await database.PrepareAsync(); return; }
        catch (Exception e) when (attempt < 10)
        {
            app.Logger.LogWarning("База ще не відповідає (спроба {Attempt}): {Message}", attempt, e.Message);
            await Task.Delay(TimeSpan.FromSeconds(2));
        }
}
