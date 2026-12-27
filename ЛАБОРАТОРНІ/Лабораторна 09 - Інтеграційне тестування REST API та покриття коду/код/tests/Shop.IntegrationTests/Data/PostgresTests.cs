using Microsoft.EntityFrameworkCore;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Infrastructure.Persistence;
using Testcontainers.PostgreSql;

namespace Shop.IntegrationTests.Data;

/// <summary>
/// Справжній PostgreSQL у контейнері, один на весь клас. Без Docker тести пропускаються,
/// але на сервері збирання (там є змінна CI) пропуск був би обманом, тому вони падають.
/// </summary>
public sealed class PostgresFixture : IAsyncLifetime
{
    private PostgreSqlContainer? container;
    public string? Unavailable { get; private set; }

    public async ValueTask InitializeAsync()
    {
        try
        {
            container = new PostgreSqlBuilder("postgres:17-alpine").Build();
            await container.StartAsync();
        }
        catch (Exception e) when (Environment.GetEnvironmentVariable("CI") is null)
        {
            Unavailable = $"Docker недоступний: {e.GetType().Name}";
            return;
        }
        await using var db = NewContext();
        await db.Database.EnsureCreatedAsync();
    }

    public ShopDbContext NewContext() =>
        new(new DbContextOptionsBuilder<ShopDbContext>()
            .UseNpgsql(container!.GetConnectionString()).Options);

    public ValueTask DisposeAsync() =>
        container?.DisposeAsync() ?? ValueTask.CompletedTask;
}

[Trait("Потребує", "Docker")]
public sealed class PostgresTests(PostgresFixture postgres) : IClassFixture<PostgresFixture>
{
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    private void RequireDocker() =>
        Assert.SkipWhen(postgres.Unavailable is not null, postgres.Unavailable ?? "");

    [Fact]
    public async Task Order_SavedAndRead_IsWhole()
    {
        RequireDocker();
        await using (var db = postgres.NewContext())
        {
            db.Orders.Add(Sample.Paid("P-0001", "7315"));
            await db.SaveChangesAsync(Ct);
        }

        await using var fresh = postgres.NewContext();
        var order = await new OrderRepository(fresh).FindAsync("P-0001", Ct);

        order!.Total().Should().Be(new Money(551m));
        order.PickupCode.Should().Be(new PickupCode("7315"));
        order.ReservedUntil.Should().Be(Sample.Noon.AddMinutes(30));
    }

    [Fact]
    public async Task FiftyBuyers_TenItems_ExactlyTenOrdersAndNothingLeft()
    {
        RequireDocker();
        await using (var db = postgres.NewContext())
        {
            db.Stock.Add(Sample.Stock("TEN", 10));
            await db.SaveChangesAsync(Ct);
        }

        var sold = await Task.WhenAll(Enumerable.Range(1, 50).Select(BuyAsync));

        sold.Count(ok => ok).Should().Be(10);
        await using var check = postgres.NewContext();
        (await check.Stock.SingleAsync(s => s.Sku == "TEN", Ct)).Left.Should().Be(0);
        (await check.Reservations.CountAsync(r => r.Sku == "TEN", Ct)).Should().Be(10);
    }

    /// <summary>Покупець, якому завадив інший, пробує ще раз, доки товар є.</summary>
    private async Task<bool> BuyAsync(int buyer)
    {
        while (true)
        {
            await using var db = postgres.NewContext();
            var item = new OrderItem("TEN", "Останні десять", new Money(1m), 1);
            var shortages = await new StockStore(db)
                .TryReserveAsync($"B-{buyer}", 1, [item], Ct);
            if (shortages.Count > 0)
                return false;
            try
            {
                await ((IUnitOfWork)db).SaveChangesAsync(Ct);
                return true;
            }
            catch (ConcurrencyException)
            {
                // хтось устиг раніше: читаємо залишок заново
            }
        }
    }
}
