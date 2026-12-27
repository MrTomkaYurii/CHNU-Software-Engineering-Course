using System.Diagnostics;
using Shop.Core;

var builder = WebApplication.CreateBuilder(args);

// Усі налаштування приходять ззовні: змінні середовища ConnectionStrings__Shop, Broker__Url, Shop__Version, Shop__Greeting.
var settings = builder.Configuration;
var database = new Database(settings.GetConnectionString("Shop") ?? throw new InvalidOperationException("Не задано ConnectionStrings__Shop"));
var broker = new Broker(settings["Broker:Url"] ?? throw new InvalidOperationException("Не задано Broker__Url"));
var version = settings["Shop:Version"] ?? "1.0";

var app = builder.Build();

app.MapGet("/", () => new { version, host = Environment.MachineName, greeting = settings["Shop:Greeting"] ?? "Вітаємо в крамниці" });
app.MapGet("/catalog", () => database.CatalogAsync());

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

// Навчальні: завантажити процесор, щоб побачити автомасштабування, і зайняти пам'ять, щоб побачити OOMKilled.
app.MapGet("/work", (int ms = 100) =>
{
    var clock = Stopwatch.StartNew();
    double x = 0;
    while (clock.ElapsedMilliseconds < ms) x += Math.Sqrt(clock.ElapsedTicks);
    return Environment.MachineName;
});
app.MapGet("/eat", (int mb) =>
{
    var held = new List<byte[]>();
    for (int i = 0; i < mb; i++) { var block = new byte[1 << 20]; Array.Fill(block, (byte)1); held.Add(block); }
    return $"зайнято {held.Count} МБ";
});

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
