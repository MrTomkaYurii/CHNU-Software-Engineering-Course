using Microsoft.EntityFrameworkCore;
using Orders.Bll;
using Orders.Dal;

namespace Orders.IntegrationTests.Dal;

public class OrderRepositoryTests : IDisposable
{
    private readonly SqliteDatabase database = new();
    public void Dispose() => database.Dispose();

    [Fact]
    public async Task Add_ThenFindInNewContext_ReturnsWholeOrder()
    {
        await using (var db = database.NewContext()) await new OrderRepository(db).AddAsync(Sample.Order("A-1"));

        await using var fresh = database.NewContext();             // інший контекст: читаємо базу, а не кеш
        var order = await new OrderRepository(fresh).FindAsync("A-1");

        Assert.NotNull(order);
        Assert.Equal(400m, order.Total());
        Assert.Equal(Sample.Noon.AddMinutes(30), order.ReservedUntil);
    }

    [Fact]
    public async Task Find_Missing_ReturnsNull()
    {
        await using var db = database.NewContext();
        Assert.Null(await new OrderRepository(db).FindAsync("NOPE"));
    }

    [Fact]
    public async Task Save_ChangedOrder_IsStoredWithPayment()
    {
        await using (var db = database.NewContext())
        {
            var repo = new OrderRepository(db);
            await repo.AddAsync(Sample.Order("A-1"));
            (await repo.FindAsync("A-1"))!.RegisterPayment(new Payment("op-1", 400, true));
            await repo.SaveAsync();
        }
        await using var fresh = database.NewContext();
        var order = await new OrderRepository(fresh).FindAsync("A-1");
        Assert.Equal(OrderState.Paid, order!.State);
        Assert.Equal("op-1", Assert.Single(order.Payments).OperationId);
    }

    [Fact]
    public async Task Add_SameNumberTwice_DatabaseRefuses()
    {
        await using var db = database.NewContext();
        var repo = new OrderRepository(db);
        await repo.AddAsync(Sample.Order("A-1"));
        await Assert.ThrowsAsync<DbUpdateException>(() => repo.AddAsync(Sample.Order("A-1")));
    }

    [Fact]
    public async Task OfStore_FiltersAndSorts()
    {
        await using var db = database.NewContext();
        var repo = new OrderRepository(db);
        foreach (var (n, s) in new[] { ("B-2", 1), ("A-1", 1), ("C-3", 2) }) await repo.AddAsync(Sample.Order(n, s));
        Assert.Equal(["A-1", "B-2"], (await repo.OfStoreAsync(1)).Select(o => o.Number));
    }

    [Fact]
    public async Task Overdue_TakesOnlyExpiredAndUnpaid()
    {
        await using var db = database.NewContext();
        var repo = new OrderRepository(db);
        var paid = Sample.Order("PAID", minutes: -1);
        paid.RegisterPayment(new Payment("op-1", 400, true));
        foreach (var o in new[] { Sample.Order("LATE", minutes: 0), Sample.Order("FRESH", minutes: 1), paid }) await repo.AddAsync(o);
        Assert.Equal("LATE", Assert.Single(await repo.OverdueAsync(Sample.Noon)).Number);
    }
}
