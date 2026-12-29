using System.Text.Json.Serialization;
using Shop.Api;

var builder = WebApplication.CreateBuilder(args);
builder.AddShopObservability();                     // метрики, траси, журнал: файл Observability.cs
builder.Services.AddOpenApi();                      // опис API на /openapi/v1.json
builder.Services.AddSingleton<OrderBook>();
builder.Services.AddSingleton<ReceiptClient>();
builder.Services.AddHostedService(services => services.GetRequiredService<ReceiptClient>());
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.NumberHandling = JsonNumberHandling.Strict);   // число, а не рядок із числом

var app = builder.Build();
app.Use((context, next) => { context.Response.Headers["X-Served-By"] = "new"; return next(context); });
app.MapOpenApi();
app.MapPrometheusScrapingEndpoint().DisableHttpMetrics();   // /metrics; запити Prometheus не рахуємо

app.MapGet("/catalog", OrderEndpoints.Catalog);
app.MapPost("/api/v2/orders", OrderEndpoints.CreateAsync);
app.MapGet("/api/v2/orders/{number:int}", OrderEndpoints.Find);
app.MapGet("/api/v1/orders/{number:int}", OrderEndpoints.FindOld).WithSunset(
    deprecated: new DateTimeOffset(2027, 3, 1, 0, 0, 0, TimeSpan.Zero),
    sunset: new DateTimeOffset(2027, 9, 1, 0, 0, 0, TimeSpan.Zero),
    successor: "/api/v2/orders/{number}");

// Прапорець: чекати на чек (Wait) чи відкласти його в чергу (Queue). Перемикається без випуску.
app.MapPost("/ops/receipts/{mode}", (ReceiptMode mode, ReceiptClient receipts) => { receipts.Mode = mode; return $"чеки: {mode}\n"; })
   .ExcludeFromDescription();
app.Run();
