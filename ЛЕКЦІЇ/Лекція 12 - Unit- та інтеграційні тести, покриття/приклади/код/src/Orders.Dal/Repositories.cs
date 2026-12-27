using Microsoft.EntityFrameworkCore;
using Orders.Bll;

namespace Orders.Dal;

public class OrderRepository(OrdersDb db) : IOrderRepository
{
    public async Task AddAsync(Order order) { db.Orders.Add(order); await db.SaveChangesAsync(); }

    public Task<Order?> FindAsync(string number) => db.Orders.SingleOrDefaultAsync(o => o.Number == number);

    public async Task<IReadOnlyList<Order>> OfStoreAsync(int storeId) =>
        await db.Orders.Where(o => o.StoreId == storeId).OrderBy(o => o.Number).ToListAsync();

    public async Task<IReadOnlyList<Order>> OverdueAsync(DateTimeOffset now) =>
        await db.Orders.Where(o => o.State == OrderState.Placed && o.ReservedUntil <= now).ToListAsync();

    public Task SaveAsync() => db.SaveChangesAsync();
}

public class Warehouse(OrdersDb db) : ICatalog, IStock
{
    public async Task<Product?> FindAsync(string sku) =>
        await db.Products.Where(p => p.Sku == sku).Select(p => new Product(p.Sku, p.Name, p.Price)).SingleOrDefaultAsync();

    public async Task<IReadOnlyList<Shortage>> TryReserveAsync(IReadOnlyList<Line> lines)
    {
        await using var tx = await db.Database.BeginTransactionAsync();
        var shortages = new List<Shortage>();
        foreach (var line in lines)
        {
            // Перевірка й зменшення одним оператором: двоє покупців не заберуть останній товар
            int changed = await db.Products.Where(p => p.Sku == line.Sku && p.Available >= line.Quantity)
                .ExecuteUpdateAsync(s => s.SetProperty(p => p.Available, p => p.Available - line.Quantity));
            if (changed == 0)
                shortages.Add(new Shortage(line.Sku,
                    await db.Products.Where(p => p.Sku == line.Sku).Select(p => p.Available).SingleOrDefaultAsync()));
        }
        if (shortages.Count == 0) await tx.CommitAsync(); else await tx.RollbackAsync();
        return shortages;
    }

    public async Task ReleaseAsync(IReadOnlyList<Line> lines)
    {
        foreach (var line in lines)
            await db.Products.Where(p => p.Sku == line.Sku)
                .ExecuteUpdateAsync(s => s.SetProperty(p => p.Available, p => p.Available + line.Quantity));
    }
}
