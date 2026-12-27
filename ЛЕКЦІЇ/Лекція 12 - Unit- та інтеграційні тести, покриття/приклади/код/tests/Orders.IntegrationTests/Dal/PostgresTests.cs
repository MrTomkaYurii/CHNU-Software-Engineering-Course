using Microsoft.EntityFrameworkCore;
using Orders.Bll;
using Orders.Dal;
using Testcontainers.PostgreSql;

namespace Orders.IntegrationTests.Dal;

/// <summary>Справжній PostgreSQL у контейнері: один на весь клас. Без Docker тести пропускаються.</summary>
public class PostgresFixture : IAsyncLifetime
{
    private PostgreSqlContainer? container;
    public string? Reason { get; private set; }

    public async ValueTask InitializeAsync()
    {
        try
        {
            container = new PostgreSqlBuilder("postgres:17-alpine").Build();
            await container.StartAsync();
            await using var db = NewContext();
            await db.Database.EnsureCreatedAsync();
        }
        catch (Exception e) { Reason = "Docker недоступний: " + e.GetType().Name; }
    }

    public OrdersDb NewContext() =>
        new(new DbContextOptionsBuilder<OrdersDb>().UseNpgsql(container!.GetConnectionString()).Options);

    public async ValueTask DisposeAsync() { if (container is not null) await container.DisposeAsync(); }
}

[Trait("Потребує", "Docker")]
public class PostgresTests(PostgresFixture postgres) : IClassFixture<PostgresFixture>
{
    [Fact]
    public async Task HundredBuyers_TenGoods_ExactlyTenSold()
    {
        Assert.SkipWhen(postgres.Reason is not null, postgres.Reason ?? "");
        await using (var db = postgres.NewContext())
        {
            db.Products.Add(new ProductRow { Sku = "TEN", Name = "Останні десять", Price = 1, Available = 10 });
            await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        }

        var results = await Task.WhenAll(Enumerable.Range(0, 100).Select(async _ =>
        {
            await using var db = postgres.NewContext();
            return (await new Warehouse(db).TryReserveAsync([new Line("TEN", 1)])).Count == 0;
        }));

        await using var check = postgres.NewContext();
        Assert.Equal(10, results.Count(ok => ok));
        Assert.Equal(0, check.Products.Single(p => p.Sku == "TEN").Available);
    }

    [Fact]
    public async Task MaxLength_IsEnforced()                       // SQLite цей рядок приймає
    {
        Assert.SkipWhen(postgres.Reason is not null, postgres.Reason ?? "");
        await using var db = postgres.NewContext();
        await Assert.ThrowsAsync<DbUpdateException>(() =>
            new OrderRepository(db).AddAsync(new Order("LONG", 1, new string('9', 500), Sample.Noon)));
    }
}
