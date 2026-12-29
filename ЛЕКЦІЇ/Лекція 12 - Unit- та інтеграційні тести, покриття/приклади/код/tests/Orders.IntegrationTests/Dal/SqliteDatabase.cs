using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Orders.Bll;
using Orders.Dal;

namespace Orders.IntegrationTests.Dal;

/// <summary>Нова база в пам'яті для кожного тесту. База живе, доки відкрите з'єднання.</summary>
public sealed class SqliteDatabase : IDisposable
{
    private readonly SqliteConnection connection = new("Data Source=:memory:");

    public SqliteDatabase()
    {
        connection.Open();
        using var db = NewContext();
        db.Database.EnsureCreated();
        db.Products.Add(new ProductRow { Sku = "TEA", Name = "Чай", Price = 200, Available = 3 });
        db.SaveChanges();
    }

    public OrdersDb NewContext() => new(new DbContextOptionsBuilder<OrdersDb>().UseSqlite(connection).Options);
    public void Dispose() => connection.Dispose();
}

public static class Sample
{
    public static readonly DateTimeOffset Noon = new(2026, 3, 10, 12, 0, 0, TimeSpan.Zero);
    public static Order Order(string number, int store = 1, int minutes = 30)
    {
        var o = new Order(number, store, "+380501234567", Noon.AddMinutes(minutes));
        o.AddItem(new OrderItem("TEA", "Чай", 200, 2));
        return o;
    }
}
