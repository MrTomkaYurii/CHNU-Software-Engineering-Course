using Microsoft.EntityFrameworkCore;
using Shop.Domain.Catalog;
using Shop.Domain.Common;
using Shop.Domain.Staff;
using Shop.Infrastructure.Security;

namespace Shop.Infrastructure.Persistence;

/// <summary>Навчальні дані: 6 товарів, 2 магазини, 3 працівники.</summary>
public static class SeedData
{
    public const string DemoPassword = "Shop-2026";

    public static async Task InitializeAsync(ShopDbContext db, CancellationToken ct = default)
    {
        await db.Database.EnsureCreatedAsync(ct);
        if (await db.Products.AnyAsync(ct))
            return;

        (string Sku, string Name, decimal Price, int Store1, int Store2)[] goods =
        [
            ("TEA-01", "Чай карпатський", 120.50m, 20, 5),
            ("TEA-02", "Чай м'ятний", 95.00m, 2, 0),
            ("COF-01", "Кава мелена", 310.00m, 12, 8),
            ("HON-01", "Мед гірський", 245.90m, 1, 3),
            ("CUP-01", "Горнятко керамічне", 180.00m, 0, 10),
            ("CHO-01", "Шоколад чорний", 75.25m, 99, 99)
        ];
        foreach (var g in goods)
        {
            db.Products.Add(new Product(g.Sku, g.Name, new Money(g.Price)));
            db.Stock.Add(new StockItem(1, g.Sku, g.Store1));
            db.Stock.Add(new StockItem(2, g.Sku, g.Store2));
        }
        db.Employees.AddRange(
            new Employee("cashier1", Role.Cashier, 1, Pbkdf2PasswordHasher.Hash(DemoPassword)),
            new Employee("cashier2", Role.Cashier, 2, Pbkdf2PasswordHasher.Hash(DemoPassword)),
            new Employee("manager1", Role.Manager, 1, Pbkdf2PasswordHasher.Hash(DemoPassword)));
        await db.SaveChangesAsync(ct);
    }
}
