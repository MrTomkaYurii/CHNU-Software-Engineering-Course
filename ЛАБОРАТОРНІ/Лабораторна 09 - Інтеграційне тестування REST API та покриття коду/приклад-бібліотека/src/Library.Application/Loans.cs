using Library.Domain;

namespace Library.Application;

public interface ILoanRepository
{
    Task AddAsync(Loan loan, CancellationToken ct);
    Task<Loan?> FindAsync(Guid id, CancellationToken ct);
}

public sealed class LoanService(ILoanRepository loans, TimeProvider clock)
{
    public async Task<Loan> StartAsync(string book, CancellationToken ct)
    {
        var loan = Loan.Start(book, clock.GetUtcNow());
        await loans.AddAsync(loan, ct);
        return loan;
    }

    public Task<Loan?> FindAsync(Guid id, CancellationToken ct) => loans.FindAsync(id, ct);
}
