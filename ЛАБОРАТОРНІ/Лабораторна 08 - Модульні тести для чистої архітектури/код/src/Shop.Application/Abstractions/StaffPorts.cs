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
