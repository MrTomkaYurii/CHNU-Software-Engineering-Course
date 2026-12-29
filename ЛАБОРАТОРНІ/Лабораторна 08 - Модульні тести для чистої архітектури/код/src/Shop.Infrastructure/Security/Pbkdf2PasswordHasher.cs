using System.Security.Cryptography;
using Shop.Application.Abstractions;

namespace Shop.Infrastructure.Security;

/// <summary>Запис «сіль.хеш». Самого пароля система не зберігає.</summary>
public sealed class Pbkdf2PasswordHasher : IPasswordHasher
{
    private const int Iterations = 210_000;

    public static string Hash(string password)
    {
        var salt = RandomNumberGenerator.GetBytes(16);
        return $"{Convert.ToBase64String(salt)}.{Convert.ToBase64String(Derive(password, salt))}";
    }

    public bool Verify(string password, string hash)
    {
        var parts = hash.Split('.');
        return CryptographicOperations.FixedTimeEquals(
            Derive(password, Convert.FromBase64String(parts[0])), Convert.FromBase64String(parts[1]));
    }

    private static byte[] Derive(string password, byte[] salt) =>
        Rfc2898DeriveBytes.Pbkdf2(password, salt, Iterations, HashAlgorithmName.SHA512, 32);
}
