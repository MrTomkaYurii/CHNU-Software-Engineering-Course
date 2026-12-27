using Microsoft.EntityFrameworkCore;
using Orders.Bll;
using Orders.Dal;

namespace Orders.IntegrationTests.Dal;

/// <summary>Що пропускає або чого не вміє постачальник InMemory. Кожен тест фіксує його справжню поведінку.</summary>
public class InMemoryLies
{
    private static OrdersDb Db() => new(new DbContextOptionsBuilder<OrdersDb>().UseInMemoryDatabase(Guid.NewGuid().ToString()).Options);

    [Fact]
    public async Task UniqueIndex_IsIgnored()
    {
        await using var db = Db();
        var repo = new OrderRepository(db);
        await repo.AddAsync(Sample.Order("A-1"));
        await repo.AddAsync(Sample.Order("A-1"));                  // справжня база відмовила б
        Assert.Equal(2, await db.Orders.CountAsync(TestContext.Current.CancellationToken));
    }

    [Fact]
    public async Task CheckConstraint_IsIgnored()
    {
        await using var db = Db();
        db.Products.Add(new ProductRow { Sku = "TEA", Name = "Чай", Price = 200, Available = -5 });
        Assert.Equal(1, await db.SaveChangesAsync(TestContext.Current.CancellationToken));
    }

    [Fact]
    public async Task TransactionAndExecuteUpdate_AreNotSupported()
    {
        await using var db = Db();
        await Assert.ThrowsAsync<InvalidOperationException>(() => new Warehouse(db).TryReserveAsync([new Line("TEA", 1)]));
    }
}

/// <summary>SQLite теж не є робочою СКБД: обмеження довжини рядка вона записує в схему, але не виконує.</summary>
public class SqliteLimits
{
    [Fact]
    public async Task MaxLength_IsIgnored()
    {
        using var database = new SqliteDatabase();
        await using var db = database.NewContext();
        await new OrderRepository(db).AddAsync(new Order("A-1", 1, new string('9', 500), Sample.Noon));
        Assert.Equal(500, (await db.Orders.SingleAsync(TestContext.Current.CancellationToken)).Phone.Length);
    }
}
