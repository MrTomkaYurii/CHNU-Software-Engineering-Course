using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;
using Library.UiTests;
using Xunit.Sdk;
using Xunit.v3;

[assembly: AssemblyFixture(typeof(LibraryServer))]
[assembly: Parallelization(Mode = ParallelMode.None)]   // одне вікно за раз

namespace Library.UiTests;

/// <summary>
/// Один застосунок на весь прогін: справжній порт, бо браузер є окремою програмою,
/// і власна чиста база в тимчасовому файлі.
/// </summary>
public sealed class LibraryServer : WebApplicationFactory<Program>
{
    private readonly string database =
        Path.Combine(Path.GetTempPath(), $"library-ui-{Guid.NewGuid():N}.db");

    public string Url { get; }

    public LibraryServer()
    {
        UseKestrel(0);                                       // 0: будь-який вільний порт
        StartServer();
        Url = ClientOptions.BaseAddress.ToString().TrimEnd('/');
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder) =>
        builder.UseSetting("Database:ConnectionString", $"Data Source={database}");

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        SqliteConnection.ClearAllPools();
        File.Delete(database);
    }
}
