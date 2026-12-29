using System.Diagnostics.Metrics;
using OpenTelemetry.Metrics;
using OpenTelemetry.Resources;
using OpenTelemetry.Trace;

namespace Shop.Api;

/// <summary>Власні метрики магазину.</summary>
public class ShopMetrics
{
    private readonly UpDownCounter<int> pending;
    public ShopMetrics(IMeterFactory factory) =>
        pending = factory.Create("Shop.Receipts").CreateUpDownCounter<int>("shop.receipts.pending", description: "Чеки в черзі");
    public void Pending(int change) => pending.Add(change);
}

public static class Observability
{
    public static void AddShopObservability(this WebApplicationBuilder builder)
    {
        builder.Services.AddSingleton<ShopMetrics>();

        // Журнал: один рядок JSON на подію, усередині TraceId.
        builder.Logging.ClearProviders().AddJsonConsole(o => { o.IncludeScopes = true; o.TimestampFormat = "O"; o.UseUtcTimestamp = true;
            o.JsonWriterOptions = new() { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }; });
        // Каркас пише по шість рядків на запит. Лишаємо попередження: за п'ять хвилин це 3 МБ замість 39.
        builder.Logging.AddFilter("Microsoft", LogLevel.Warning).AddFilter("System", LogLevel.Warning);

        builder.Services.AddOpenTelemetry()
            .ConfigureResource(r => r.AddService("shop-api"))
            // Метрики: числа для панелі й сповіщень.
            .WithMetrics(metrics => metrics
                .AddMeter("Microsoft.AspNetCore.Hosting", "System.Net.Http", "Shop.*")
                .AddView("http.server.request.duration", new ExplicitBucketHistogramConfiguration
                    { Boundaries = [0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30] })
                .AddPrometheusExporter())
            // Траси: шлях одного запиту крізь служби.
            .WithTracing(tracing => tracing
                .AddAspNetCoreInstrumentation(o => o.Filter = c => c.Request.Path != "/metrics")
                .AddHttpClientInstrumentation()
                .AddOtlpExporter());
    }
}
