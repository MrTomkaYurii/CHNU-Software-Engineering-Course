namespace Shop.Domain.Staff;

public enum Role { Cashier, Manager }

public enum SignInOutcome { Success, WrongPassword, Locked }

/// <summary>Працівник магазину. Після 5 хибних паролів поспіль вхід закрито на 15 хвилин (НФВ-4).</summary>
public sealed class Employee(string login, Role role, int storeId, string passwordHash)
{
    public const int MaxFailedAttempts = 5;
    public static readonly TimeSpan LockTime = TimeSpan.FromMinutes(15);

    public string Login { get; } = login;
    public Role Role { get; } = role;
    public int StoreId { get; } = storeId;
    public string PasswordHash { get; } = passwordHash;
    public int FailedAttempts { get; private set; }
    public DateTimeOffset? LockedUntil { get; private set; }

    public SignInOutcome SignIn(bool passwordMatches, DateTimeOffset now)
    {
        if (now < LockedUntil)
            return SignInOutcome.Locked;
        if (passwordMatches)
        {
            FailedAttempts = 0;
            LockedUntil = null;
            return SignInOutcome.Success;
        }
        FailedAttempts++;
        if (FailedAttempts < MaxFailedAttempts)
            return SignInOutcome.WrongPassword;
        FailedAttempts = 0;
        LockedUntil = now + LockTime;
        return SignInOutcome.Locked;
    }
}
