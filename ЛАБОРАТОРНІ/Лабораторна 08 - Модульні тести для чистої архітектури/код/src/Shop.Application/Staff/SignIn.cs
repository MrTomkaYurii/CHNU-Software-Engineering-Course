using MediatR;
using Shop.Application.Abstractions;
using Shop.Domain.Staff;

namespace Shop.Application.Staff;

/// <summary>НФВ-4: вхід працівника.</summary>
public sealed record SignInCommand(string Login, string Password) : IRequest<SignInResult>;

public sealed record SignInResult(SignInOutcome Outcome, string? Token = null);

public sealed class SignInHandler(
    IEmployeeRepository employees, IPasswordHasher hasher, ITokenIssuer tokens,
    IUnitOfWork unitOfWork, TimeProvider clock)
    : IRequestHandler<SignInCommand, SignInResult>
{
    public async Task<SignInResult> Handle(SignInCommand command, CancellationToken ct)
    {
        var employee = await employees.FindAsync(command.Login, ct);
        if (employee is null)
            return new SignInResult(SignInOutcome.WrongPassword);              // не кажемо, що логіна немає

        var matches = hasher.Verify(command.Password, employee.PasswordHash);
        var outcome = employee.SignIn(matches, clock.GetUtcNow());
        await unitOfWork.SaveChangesAsync(ct);
        return new SignInResult(outcome, outcome == SignInOutcome.Success ? tokens.Issue(employee) : null);
    }
}
