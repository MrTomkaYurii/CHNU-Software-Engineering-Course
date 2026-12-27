using Orders.Bll;
using Orders.Dal;

namespace Orders.IntegrationTests.Dal;

public class WarehouseTests : IDisposable
{
    private readonly SqliteDatabase database = new();
    public void Dispose() => database.Dispose();

    private int Available() { using var db = database.NewContext(); return db.Products.Single(p => p.Sku == "TEA").Available; }

    [Fact]
    public async Task Find_ReturnsPriceFromDatabase()
    {
        await using var db = database.NewContext();
        Assert.Equal(new Product("TEA", "Чай", 200m), await new Warehouse(db).FindAsync("TEA"));
    }

    [Theory]
    [InlineData(2, 0, 1), InlineData(3, 0, 0), InlineData(4, 1, 3)]
    public async Task Reserve_Boundaries(int quantity, int shortages, int left)
    {
        await using var db = database.NewContext();
        Assert.Equal(shortages, (await new Warehouse(db).TryReserveAsync([new Line("TEA", quantity)])).Count);
        Assert.Equal(left, Available());
    }

    [Fact]
    public async Task Reserve_OneLineMissing_OthersAreRolledBack()
    {
        await using var db = database.NewContext();
        var result = await new Warehouse(db).TryReserveAsync([new Line("TEA", 1), new Line("CUP", 1)]);
        Assert.Equal(new Shortage("CUP", 0), Assert.Single(result));
        Assert.Equal(3, Available());                              // чай повернувся разом із транзакцією
    }

    [Fact]
    public async Task Release_ReturnsGoods()
    {
        await using var db = database.NewContext();
        var w = new Warehouse(db);
        await w.TryReserveAsync([new Line("TEA", 2)]);
        await w.ReleaseAsync([new Line("TEA", 2)]);
        Assert.Equal(3, Available());
    }
}
