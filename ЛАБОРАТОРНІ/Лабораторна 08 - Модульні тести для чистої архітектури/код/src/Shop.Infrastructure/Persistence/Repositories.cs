using Microsoft.EntityFrameworkCore;
using Shop.Application.Abstractions;
using Shop.Domain.Catalog;
using Shop.Domain.Orders;
using Shop.Domain.Staff;

namespace Shop.Infrastructure.Persistence;

public sealed class OrderRepository(ShopDbContext db) : IOrderRepository
{
    public async Task<string> NextNumberAsync(CancellationToken ct)
    {
        var next = new OrderNumber();
        db.OrderNumbers.Add(next);
        await db.SaveChangesAsync(ct);
        return $"Z-{next.Id:0000}";
    }

    public void Add(Order order) => db.Orders.Add(order);

    public Task<Order?> FindAsync(string number, CancellationToken ct) =>
        db.Orders.FirstOrDefaultAsync(o => o.Number == number, ct);

    public async Task<IReadOnlyList<Order>> ActiveInStoreAsync(int storeId, CancellationToken ct) =>
        await db.Orders.AsNoTracking()
            .Where(o => o.StoreId == storeId && (o.State == OrderState.Paid || o.State == OrderState.Ready))
            .OrderBy(o => o.Number)
            .ToListAsync(ct);

    public async Task<IReadOnlyList<string>> ExpiredAsync(DateTimeOffset now, CancellationToken ct) =>
        await db.Orders
            .Where(o => o.State == OrderState.Placed && o.ReservedUntil <= now)
            .Select(o => o.Number)
            .ToListAsync(ct);

    public Task<bool> IsCodeInUseAsync(int storeId, PickupCode code, CancellationToken ct) =>
        db.Orders.AnyAsync(o => o.StoreId == storeId && o.PickupCode == code
            && (o.State == OrderState.Paid || o.State == OrderState.Ready), ct);
}

public sealed class ProductRepository(ShopDbContext db) : IProductRepository
{
    public Task<Product?> FindAsync(string sku, CancellationToken ct) =>
        db.Products.FirstOrDefaultAsync(p => p.Sku == sku, ct);

    public async Task<IReadOnlyList<Product>> ListAsync(CancellationToken ct) =>
        await db.Products.AsNoTracking().OrderBy(p => p.Name).ToListAsync(ct);
}

public sealed class EmployeeRepository(ShopDbContext db) : IEmployeeRepository
{
    public Task<Employee?> FindAsync(string login, CancellationToken ct) =>
        db.Employees.FirstOrDefaultAsync(e => e.Login == login, ct);
}

/// <summary>Зміни зберігає IUnitOfWork разом із замовленням: резерв і замовлення або є обоє, або немає.</summary>
public sealed class StockStore(ShopDbContext db) : IStock
{
    public async Task<IReadOnlyList<Shortage>> TryReserveAsync(
        string orderNumber, int storeId, IReadOnlyList<OrderItem> items, CancellationToken ct)
    {
        var skus = items.Select(i => i.Sku).ToList();
        var stock = await db.Stock.Where(s => s.StoreId == storeId && skus.Contains(s.Sku))
            .ToDictionaryAsync(s => s.Sku, ct);

        var shortages = items
            .Where(i => i.Quantity > (stock.GetValueOrDefault(i.Sku)?.Left ?? 0))
            .Select(i => new Shortage(i.Sku, stock.GetValueOrDefault(i.Sku)?.Left ?? 0))
            .ToList();
        if (shortages.Count > 0)
            return shortages;                                  // нічого не змінено

        foreach (var item in items)
        {
            stock[item.Sku].Reserve(item.Quantity);
            db.Reservations.Add(new Reservation
            {
                OrderNumber = orderNumber, StoreId = storeId, Sku = item.Sku, Quantity = item.Quantity
            });
        }
        return [];
    }

    public async Task ReleaseAsync(string orderNumber, CancellationToken ct)
    {
        foreach (var r in await db.Reservations.Where(r => r.OrderNumber == orderNumber).ToListAsync(ct))
        {
            var item = await db.Stock.FirstAsync(s => s.StoreId == r.StoreId && s.Sku == r.Sku, ct);
            item.Release(r.Quantity);
            db.Reservations.Remove(r);
        }
    }

    public async Task<IReadOnlyDictionary<string, int>> LeftAsync(int storeId, CancellationToken ct) =>
        await db.Stock.AsNoTracking().Where(s => s.StoreId == storeId)
            .ToDictionaryAsync(s => s.Sku, s => s.Left, ct);
}
