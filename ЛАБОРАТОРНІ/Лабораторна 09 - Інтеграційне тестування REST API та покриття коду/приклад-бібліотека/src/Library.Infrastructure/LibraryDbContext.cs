using Library.Application;
using Library.Domain;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Storage.ValueConversion;

namespace Library.Infrastructure;

public sealed class LibraryDbContext(DbContextOptions<LibraryDbContext> options)
    : DbContext(options)
{
    public DbSet<Loan> Loans => Set<Loan>();

    // SQLite не вміє порівнювати й сортувати дати із зоною, тому зберігаємо їх числом
    protected override void ConfigureConventions(ModelConfigurationBuilder builder) =>
        builder.Properties<DateTimeOffset>()
            .HaveConversion<DateTimeOffsetToBinaryConverter>();
}

public sealed class LoanRepository(LibraryDbContext db) : ILoanRepository
{
    public async Task AddAsync(Loan loan, CancellationToken ct)
    {
        db.Loans.Add(loan);
        await db.SaveChangesAsync(ct);
    }

    public Task<Loan?> FindAsync(Guid id, CancellationToken ct) =>
        db.Loans.FirstOrDefaultAsync(l => l.Id == id, ct);
}
