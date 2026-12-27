using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;

namespace Library.IntegrationTests;

public sealed class LibraryApp : WebApplicationFactory<Program>
{
    private readonly SqliteConnection live = new(
        $"Data Source=library-{Guid.NewGuid():N};Mode=Memory;Cache=Shared");

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        live.Open();   // тримаємо базу живою
        builder.UseSetting("Database:ConnectionString", live.ConnectionString);
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        live.Dispose();
    }
}

public sealed class LoanTests : IDisposable
{
    private readonly LibraryApp app = new();   // нова база для кожного тесту
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public void Dispose() => app.Dispose();

    [Fact]
    public async Task Start_ThenGetByLocation_ReturnsSameBook()
    {
        var http = app.CreateClient();

        var created = await http.PostAsJsonAsync("/api/loans", new { book = "Кобзар" }, Ct);

        created.StatusCode.Should().Be(HttpStatusCode.Created);
        var loan = await http.GetFromJsonAsync<JsonElement>(created.Headers.Location, Ct);
        loan.GetProperty("book").GetString().Should().Be("Кобзар");
    }
}
