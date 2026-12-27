using Microsoft.EntityFrameworkCore;
using Orders.Bll;

namespace Orders.Dal;

public class ProductRow
{
    public required string Sku { get; set; }
    public required string Name { get; set; }
    public decimal Price { get; set; }
    public int Available { get; set; }
}

public class OrdersDb(DbContextOptions<OrdersDb> options) : DbContext(options)
{
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<ProductRow> Products => Set<ProductRow>();

    protected override void OnModelCreating(ModelBuilder b)
    {
        b.Entity<ProductRow>(p =>
        {
            p.HasKey(x => x.Sku);
            p.ToTable("Products", t => t.HasCheckConstraint("CK_Available", "\"Available\" >= 0"));
        });
        b.Entity<Order>(o =>
        {
            o.HasIndex(x => x.Number).IsUnique();                    // два замовлення з одним номером неможливі
            o.Property(x => x.Phone).HasMaxLength(13);
            o.OwnsMany(x => x.Items, i => { i.ToTable("OrderItems"); i.Property<int>("Id"); i.HasKey("Id"); });
            o.OwnsMany(x => x.Payments, p => { p.ToTable("Payments"); p.Property<int>("Id"); p.HasKey("Id"); });
            o.Property(x => x.ReservedUntil).HasConversion(v => v.UtcTicks, v => new DateTimeOffset(v, TimeSpan.Zero));
        });
    }
}
