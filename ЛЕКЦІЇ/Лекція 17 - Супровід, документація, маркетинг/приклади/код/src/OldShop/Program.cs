// Стара система: одна програма робить усе. Її не змінюємо, лише поступово відбираємо в неї роботу.
var builder = WebApplication.CreateBuilder(args);
builder.Logging.SetMinimumLevel(LogLevel.Warning);
var app = builder.Build();
app.Use((context, next) => { context.Response.Headers["X-Served-By"] = "old"; return next(context); });
app.MapGet("/catalog", () => "каталог зі старої системи");
app.MapGet("/api/v2/orders/{number:int}", (int number) => $"замовлення {number} зі старої системи");
app.MapPost("/api/v2/orders", () => Results.Created("/api/v2/orders/1", "оформлено старою системою"));
app.MapGet("/reports/day", () => "звіт за день зі старої системи");
app.Run();
