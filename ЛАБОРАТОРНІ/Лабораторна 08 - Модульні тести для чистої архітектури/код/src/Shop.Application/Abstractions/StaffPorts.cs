using Shop.Domain.Staff;

namespace Shop.Application.Abstractions;

public interface IEmployeeRepository
{
    Task<Employee?> FindAsync(string login, CancellationToken ct);
}

public interface IPasswordHasher
{
    bool Verify(string password, string hash);
}

public interface ITokenIssuer
{
    string Issue(Employee employee);
}

/// <summary>Імена полів у токені, про які домовилися той, хто його видає, і той, хто читає.</summary>
public static class TokenClaims
{
    public const string Store = "store";
}
