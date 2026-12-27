using System.Security.Claims;
using System.Text;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;
using Shop.Application.Abstractions;
using Shop.Domain.Staff;

namespace Shop.Infrastructure.Security;

public sealed class JwtOptions
{
    public const string Section = "Jwt";
    public string Issuer { get; set; } = "shop";
    /// <summary>Щонайменше 32 символи. У справжній системі надходить із секретів, а не з файлу.</summary>
    public string Key { get; set; } = "";
    public SymmetricSecurityKey SecurityKey => new(Encoding.UTF8.GetBytes(Key));
}

public sealed class JwtTokenIssuer(IOptions<JwtOptions> options, TimeProvider clock) : ITokenIssuer
{
    public const string StoreClaim = "store";

    public string Issue(Employee employee)
    {
        var now = clock.GetUtcNow().UtcDateTime;
        return new JsonWebTokenHandler().CreateToken(new SecurityTokenDescriptor
        {
            Issuer = options.Value.Issuer,
            Audience = options.Value.Issuer,
            IssuedAt = now,
            NotBefore = now,
            Expires = now.AddHours(8),
            Subject = new ClaimsIdentity(
            [
                new Claim("sub", employee.Login),
                new Claim("role", employee.Role.ToString()),
                new Claim(StoreClaim, employee.StoreId.ToString())
            ]),
            SigningCredentials = new SigningCredentials(options.Value.SecurityKey, SecurityAlgorithms.HmacSha256)
        });
    }
}
