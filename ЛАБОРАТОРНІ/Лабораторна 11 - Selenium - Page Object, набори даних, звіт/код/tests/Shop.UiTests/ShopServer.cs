using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;
using Microsoft.Extensions.DependencyInjection;
using Shop.UiTests;
using Xunit.Sdk;
using Xunit.v3;

[assembly: AssemblyFixture(typeof(ShopServer))]
[assembly: Parallelization(Mode = ParallelMode.None)]   // один браузер за раз

namespace Shop.UiTests;

/// <summary>
/// Один застосунок на весь прогін: справжній порт, бо браузер є окремою програмою,
/// і власна чиста база в тимчасовому файлі.
/// </summary>
public sealed class ShopServer : WebApplicationFactory<Program>
{
    private readonly string database =
        Path.Combine(Path.GetTempPath(), $"shop-ui-{Guid.NewGuid():N}.db");

    public string Url { get; }

    public ShopServer()
    {
        UseKestrel(0);                                       // 0: будь-який вільний порт
        StartServer();
        Url = ClientOptions.BaseAddress.ToString().TrimEnd('/');
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("Database:ConnectionString", $"Data Source={database}");
        var slow = Environment.GetEnvironmentVariable("SLOW");
        if (int.TryParse(slow, out var limit) && limit > 0)
            builder.ConfigureServices(s =>
                s.AddSingleton<IStartupFilter>(new SlowApi(limit)));
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        SqliteConnection.ClearAllPools();
        File.Delete(database);
    }

    /// <summary>SLOW=300: відповідь API затримується на випадковий час до 300 мс.</summary>
    private sealed class SlowApi(int limit) : IStartupFilter
    {
        public Action<IApplicationBuilder> Configure(
            Action<IApplicationBuilder> next) => app =>
        {
            app.Use(async (context, continueRequest) =>
            {
                if (context.Request.Path.StartsWithSegments("/api"))
                    await Task.Delay(Random.Shared.Next(limit));
                await continueRequest();
            });
            next(app);
        };
    }
}
