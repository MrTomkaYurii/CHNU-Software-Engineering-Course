using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Shop.Domain.Catalog;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Infrastructure.Persistence;

namespace Shop.IntegrationTests.Data;

/// <summary>Нова порожня база SQLite в пам'яті. База живе, доки відкрите з'єднання.</summary>
public sealed class SqliteDatabase : IDisposable
{
    private readonly SqliteConnection connection = new("Data Source=:memory:");

    public SqliteDatabase()
    {
        connection.Open();
        using var db = NewContext();
        db.Database.EnsureCreated();
    }

    public ShopDbContext NewContext() =>
        new(new DbContextOptionsBuilder<ShopDbContext>().UseSqlite(connection).Options);

    public void Dispose() => connection.Dispose();
}

/// <summary>Зразки сутностей для тестів сховищ.</summary>
public static class Sample
{
    public static readonly DateTimeOffset Noon = new(2026, 3, 10, 12, 0, 0, TimeSpan.Zero);

    /// <summary>Замовлення на 2 чаї й 1 каву: 2 × 120,50 + 310 = 551 грн. Резерв до 12:30.</summary>
    public static Order Order(string number, int storeId = 1) => Domain.Orders.Order.Place(
        number, storeId,
        new Recipient("Олена", PhoneNumber.Parse("+380501234567"), "olena@example.com"),
        [
            new OrderItem("TEA-01", "Чай карпатський", new Money(120.50m), 2),
            new OrderItem("COF-01", "Кава мелена", new Money(310m), 1)
        ],
        Noon);

    public static Order Paid(string number, string code, int storeId = 1)
    {
        var order = Order(number, storeId);
        order.RegisterPayment(new Payment($"op-{number}", order.Total(), true));
        order.AssignCode(new PickupCode(code));
        return order;
    }

    public static StockItem Stock(string sku, int left, int storeId = 1) => new(storeId, sku, left);
}
