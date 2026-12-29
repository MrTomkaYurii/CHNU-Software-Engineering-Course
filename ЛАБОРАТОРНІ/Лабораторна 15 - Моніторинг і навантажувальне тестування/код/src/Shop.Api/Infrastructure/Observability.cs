using Microsoft.AspNetCore.Http.Features;
using OpenTelemetry.Metrics;

namespace Shop.Api.Infrastructure;

/// <summary>
/// Метрики застосунку. Самі вимірювання вже робить .NET, тут лише вибираємо, які з них віддавати,
/// і відкриваємо сторінку /metrics на окремому порту: покупцям із порту 8080 її не видно.
/// </summary>
public static class Observability
{
    public const int MetricsPort = 9464;

    public static IServiceCollection AddShopMetrics(this IServiceCollection services)
    {
        services.AddOpenTelemetry().WithMetrics(metrics => metrics
            .AddMeter("Microsoft.AspNetCore.Hosting")                          // запити HTTP
            .AddMeter("System.Runtime")                                        // процесор, пам'ять, черга потоків
            .AddMeter("Npgsql")                                                // з'єднання й запити до бази
            .AddMeter("Shop.*")                                                // події магазину: завдання 2
            // Межі кошиків у секундах. Межа 2 обов'язкова: про неї питає НФВ-1.
            .AddView("http.server.request.duration", new ExplicitBucketHistogramConfiguration
            {
                Boundaries = [0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30]
            })
            .AddPrometheusExporter());
        return services;
    }

    public static IApplicationBuilder UseShopMetrics(this IApplicationBuilder app)
    {
        app.Use((context, next) =>
        {
            // Запити самого Prometheus не рахуємо, інакше вони змішаються з покупцями.
            if (context.Connection.LocalPort == MetricsPort
                && context.Features.Get<IHttpMetricsTagsFeature>() is { } feature)
                feature.MetricsDisabled = true;
            return next(context);
        });
        return app.UseOpenTelemetryPrometheusScrapingEndpoint(context =>
            context.Request.Path == "/metrics" && context.Connection.LocalPort == MetricsPort);
    }
}
