using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Storage.ValueConversion;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Catalog;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Domain.Staff;

namespace Shop.Infrastructure.Persistence;

/// <summary>Рядок резерву: скільки примірників відкладено для замовлення.</summary>
public sealed class Reservation
{
    public int Id { get; init; }
    public required string OrderNumber { get; init; }
    public required int StoreId { get; init; }
    public required string Sku { get; init; }
    public required int Quantity { get; init; }
}

/// <summary>Таблиця, яка видає послідовні номери замовлень.</summary>
public sealed class OrderNumber
{
    public int Id { get; init; }
}

public sealed class ShopDbContext(DbContextOptions<ShopDbContext> options) : DbContext(options), IUnitOfWork
{
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<Product> Products => Set<Product>();
    public DbSet<StockItem> Stock => Set<StockItem>();
    public DbSet<Reservation> Reservations => Set<Reservation>();
    public DbSet<Employee> Employees => Set<Employee>();
    public DbSet<OrderNumber> OrderNumbers => Set<OrderNumber>();

    async Task IUnitOfWork.SaveChangesAsync(CancellationToken ct)
    {
        try
        {
            await SaveChangesAsync(ct);
        }
        catch (DbUpdateConcurrencyException e)
        {
            ChangeTracker.Clear();
            throw new ConcurrencyException(e);
        }
    }

    protected override void ConfigureConventions(ModelConfigurationBuilder builder)
    {
        builder.Properties<Money>().HaveConversion<MoneyConverter>();
        builder.Properties<PhoneNumber>().HaveConversion<PhoneConverter>();
        builder.Properties<PickupCode>().HaveConversion<CodeConverter>();
        builder.Properties<DateTimeOffset>().HaveConversion<UnixTimeConverter>();
        builder.Properties<OrderState>().HaveConversion<string>();
        builder.Properties<Role>().HaveConversion<string>();
    }

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<Order>(e =>
        {
            e.HasKey(o => o.Number);
            e.Property(o => o.State).IsConcurrencyToken();     // СЯ-3: двоє змінюють одне замовлення
            e.OwnsOne(o => o.Recipient);
            e.Navigation(o => o.Recipient).IsRequired();
            e.OwnsMany(o => o.Items, i =>
            {
                i.ToTable("OrderItems");
                i.WithOwner().HasForeignKey("OrderNumber");
                i.HasKey("OrderNumber", nameof(OrderItem.Sku));
                i.Property(x => x.Name);
                i.Property(x => x.Price);
                i.Property(x => x.Quantity);
            });
            e.OwnsMany(o => o.Payments, p =>
            {
                p.ToTable("Payments");
                p.WithOwner().HasForeignKey("OrderNumber");
                p.HasKey("OrderNumber", nameof(Payment.OperationId));
            });
            e.HasIndex(o => new { o.StoreId, o.State });
        });
        model.Entity<Product>(e =>
        {
            e.HasKey(p => p.Sku);
            e.Property(p => p.Name);
            e.Property(p => p.Price);
            e.OwnsMany(p => p.PriceHistory, h =>
            {
                h.ToTable("PriceHistory");
                h.WithOwner().HasForeignKey("Sku");
                h.HasKey("Sku", nameof(PriceChange.ChangedAt));
            });
        });
        model.Entity<StockItem>(e =>
        {
            e.HasKey(s => new { s.StoreId, s.Sku });
            e.Property(s => s.Left).IsConcurrencyToken();      // двоє беруть останній примірник
        });
        model.Entity<Employee>(e =>
        {
            e.HasKey(x => x.Login);
            e.Property(x => x.Role);
            e.Property(x => x.StoreId);
            e.Property(x => x.PasswordHash);
        });
        model.Entity<Reservation>().HasIndex(r => r.OrderNumber);
    }

    private sealed class MoneyConverter() : ValueConverter<Money, decimal>(m => m.Amount, v => new Money(v));
    private sealed class PhoneConverter() : ValueConverter<PhoneNumber, string>(p => p.Value, v => PhoneNumber.Parse(v));
    private sealed class CodeConverter() : ValueConverter<PickupCode, string>(c => c.Value, v => new PickupCode(v));

    // Мілісекунди від 1970 року: однаково порівнюються і в SQLite, і в PostgreSQL.
    private sealed class UnixTimeConverter() : ValueConverter<DateTimeOffset, long>(
        d => d.ToUnixTimeMilliseconds(), v => DateTimeOffset.FromUnixTimeMilliseconds(v));
}
