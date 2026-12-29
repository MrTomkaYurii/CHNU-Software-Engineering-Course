using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using Microsoft.Extensions.Time.Testing;
using Orders.Bll;
using Orders.Dal;

namespace Orders.IntegrationTests.Api;

/// <summary>Увесь застосунок у пам'яті. Замінено базу, банк і годинник, решта справжня.</summary>
public class OrdersApp : WebApplicationFactory<Program>
{
    private readonly SqliteConnection connection = new("Data Source=:memory:");
    public FakeBank Bank { get; } = new();
    public FakeTimeProvider Clock { get; } = new(new DateTimeOffset(2026, 3, 10, 12, 0, 0, TimeSpan.Zero));

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        connection.Open();
        builder.ConfigureTestServices(s =>
        {
            s.RemoveAll<DbContextOptions<OrdersDb>>();
            s.RemoveAll<Microsoft.EntityFrameworkCore.Infrastructure.IDbContextOptionsConfiguration<OrdersDb>>();
            s.AddDbContext<OrdersDb>(o => o.UseSqlite(connection));
            s.RemoveAll<IPaymentGateway>().AddSingleton<IPaymentGateway>(Bank);
            s.RemoveAll<TimeProvider>().AddSingleton<TimeProvider>(Clock);
            s.AddAuthentication("Test").AddScheme<AuthenticationSchemeOptions, TestAuth>("Test", null);
        });
    }

    /// <summary>Чиста база з відомим товаром. Викликають на початку кожного тесту.</summary>
    public async Task ResetAsync()
    {
        using var scope = Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<OrdersDb>();
        await db.Database.EnsureDeletedAsync();
        await db.Database.EnsureCreatedAsync();
        db.Products.Add(new ProductRow { Sku = "TEA", Name = "Чай", Price = 200, Available = 3 });
        await db.SaveChangesAsync();
        Bank.Reset();
    }

    protected override void Dispose(bool disposing) { base.Dispose(disposing); if (disposing) connection.Dispose(); }
}

public class FakeBank : IPaymentGateway
{
    public bool Down { get; set; }
    public bool Silent { get; set; }                                               // не відповідає вчасно
    public List<string> Refunds { get; } = [];
    public void Reset() { Down = Silent = false; Refunds.Clear(); }
    public Task<string> StartAsync(string n, decimal a) =>
        Down ? throw new HttpRequestException("Банк недоступний")
        : Silent ? throw new TaskCanceledException("Банк мовчить", new TimeoutException()) : Task.FromResult($"https://bank.test/{n}");
    public Task RefundAsync(string id, decimal a) { Refunds.Add(id); return Task.CompletedTask; }
}

/// <summary>Роль приходить у заголовку X-Test-Role. Живе лише в тестовому проєкті.</summary>
public class TestAuth(IOptionsMonitor<AuthenticationSchemeOptions> o, ILoggerFactory l, UrlEncoder e)
    : AuthenticationHandler<AuthenticationSchemeOptions>(o, l, e)
{
    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        string? role = Request.Headers["X-Test-Role"];
        if (role is null) return Task.FromResult(AuthenticateResult.NoResult());
        var user = new ClaimsPrincipal(new ClaimsIdentity([new Claim(ClaimTypes.Role, role)], "Test"));
        return Task.FromResult(AuthenticateResult.Success(new AuthenticationTicket(user, "Test")));
    }
}
