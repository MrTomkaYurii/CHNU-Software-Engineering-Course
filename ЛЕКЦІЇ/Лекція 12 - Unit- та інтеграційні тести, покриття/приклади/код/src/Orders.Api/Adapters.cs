using System.Net.Http.Json;
using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Options;
using Orders.Bll;

namespace Orders.Api;

public class HttpPaymentGateway(HttpClient http) : IPaymentGateway
{
    private record Started(string Page);

    public async Task<string> StartAsync(string orderNumber, decimal amount)
    {
        var answer = await http.PostAsJsonAsync("payments", new { orderNumber, amount });
        answer.EnsureSuccessStatusCode();
        return (await answer.Content.ReadFromJsonAsync<Started>())!.Page;
    }

    public async Task RefundAsync(string operationId, decimal amount) =>
        (await http.PostAsJsonAsync($"payments/{operationId}/refund", new { amount })).EnsureSuccessStatusCode();
}

public class LogNotifier(ILogger<LogNotifier> log) : INotifier
{
    public Task SendAsync(string phone, string text) { log.LogInformation("SMS: {Text}", text); return Task.CompletedTask; }
}

public class RandomNumbers : INumbers { public string Next() => Guid.NewGuid().ToString("N")[..8].ToUpperInvariant(); }

/// <summary>Службовий ключ адміністратора; значення лежить у налаштуваннях, а не в коді.</summary>
public class ApiKeyHandler(IOptionsMonitor<AuthenticationSchemeOptions> o, ILoggerFactory l, UrlEncoder e, IConfiguration config)
    : AuthenticationHandler<AuthenticationSchemeOptions>(o, l, e)
{
    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var expected = config["AdminKey"];
        if (string.IsNullOrEmpty(expected) || Request.Headers["X-Api-Key"] != expected)
            return Task.FromResult(AuthenticateResult.NoResult());
        var id = new ClaimsIdentity([new Claim(ClaimTypes.Role, "Admin")], Scheme.Name);
        return Task.FromResult(AuthenticateResult.Success(new AuthenticationTicket(new ClaimsPrincipal(id), Scheme.Name)));
    }
}
