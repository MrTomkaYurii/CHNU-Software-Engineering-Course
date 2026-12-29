using Microsoft.EntityFrameworkCore;
using Shop.Application.Abstractions;
using Shop.Infrastructure.Persistence;

namespace Shop.IntegrationTests.Data;

/// <summary>Резерв товару: або весь кошик, або нічого.</summary>
public sealed class StockStoreTests : IDisposable
{
    private readonly SqliteDatabase database = new();
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public StockStoreTests()
    {
        using var db = database.NewContext();
        db.Stock.AddRange(
            Sample.Stock("TEA-01", 5), Sample.Stock("COF-01", 1),
            Sample.Stock("TEA-01", 9, storeId: 2));
        db.SaveChanges();
    }

    public void Dispose() => database.Dispose();

    /// <summary>Резервує 2 чаї й 1 каву в магазині 1, але ще не зберігає.</summary>
    private static Task<IReadOnlyList<Shortage>> ReserveAsync(
        ShopDbContext db, string number) =>
        new StockStore(db).TryReserveAsync(number, 1, Sample.Order(number).Items, Ct);

    private async Task<int> LeftAsync(string sku, int storeId = 1)
    {
        await using var db = database.NewContext();
        return (await new StockStore(db).LeftAsync(storeId, Ct))[sku];
    }

    [Fact]
    public async Task Reserve_EnoughGoods_ReducesOnlyThisStore()
    {
        await using var db = database.NewContext();
        var shortages = await ReserveAsync(db, "Z-0001");
        await db.SaveChangesAsync(Ct);

        shortages.Should().BeEmpty();
        (await LeftAsync("TEA-01")).Should().Be(3);
        (await LeftAsync("COF-01")).Should().Be(0);
        (await LeftAsync("TEA-01", storeId: 2)).Should().Be(9);
    }

    [Fact]
    public async Task Reserve_OneItemMissing_ReservesNothing()
    {
        await using var db = database.NewContext();
        var coffee = await db.Stock.SingleAsync(s => s.Sku == "COF-01", Ct);
        coffee.Reserve(1);   // кави більше немає
        await db.SaveChangesAsync(Ct);

        var shortages = await ReserveAsync(db, "Z-0002");
        await db.SaveChangesAsync(Ct);

        shortages.Should().Equal(new Shortage("COF-01", 0));
        (await LeftAsync("TEA-01")).Should().Be(5);   // чай не зачеплено, хоч він був
    }

    [Fact]
    public async Task Release_ReservedOrder_ReturnsGoodsOnce()
    {
        await using (var db = database.NewContext())
        {
            await ReserveAsync(db, "Z-0001");
            await db.SaveChangesAsync(Ct);
        }

        for (var i = 0; i < 2; i++)   // другий виклик не має додати зайвого
        {
            await using var db = database.NewContext();
            await new StockStore(db).ReleaseAsync("Z-0001", Ct);
            await db.SaveChangesAsync(Ct);
        }

        (await LeftAsync("TEA-01")).Should().Be(5);
        (await LeftAsync("COF-01")).Should().Be(1);
    }

    [Fact]
    public async Task Save_TwoBuyersTakeLastItem_SecondFails()
    {
        await using var first = database.NewContext();
        await using var second = database.NewContext();
        await ReserveAsync(first, "Z-0001");
        await ReserveAsync(second, "Z-0002");

        await first.SaveChangesAsync(Ct);
        var act = () => second.SaveChangesAsync(Ct);

        await act.Should().ThrowAsync<DbUpdateConcurrencyException>();
        (await LeftAsync("COF-01")).Should().Be(0);   // а не −1
    }
}
