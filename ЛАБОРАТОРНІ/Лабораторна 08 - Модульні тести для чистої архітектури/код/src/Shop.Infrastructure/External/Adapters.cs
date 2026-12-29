using System.Globalization;
using System.Security.Cryptography;
using Microsoft.Extensions.Logging;
using Shop.Application.Abstractions;
using Shop.Domain.Common;
using Shop.Domain.Orders;

namespace Shop.Infrastructure.External;

/// <summary>Навчальний банк. Сторінка оплати лежить у Shop.Api/wwwroot/bank.html.</summary>
public sealed class SimulatedBank(ILogger<SimulatedBank> logger) : IPaymentGateway
{
    public Task<string> StartAsync(string orderNumber, Money amount, CancellationToken ct) =>
        Task.FromResult($"/bank.html?order={orderNumber}&amount={amount.Amount.ToString(CultureInfo.InvariantCulture)}");

    public Task RefundAsync(string operationId, Money amount, CancellationToken ct)
    {
        logger.LogInformation("Банк повертає {Amount} за операцією {Operation}", amount, operationId);
        return Task.CompletedTask;
    }
}

/// <summary>Замість пошти пише в журнал. Телефону й адреси в журналі немає навмисно.</summary>
public sealed class LogNotifier(ILogger<LogNotifier> logger) : INotifier
{
    public Task SendAsync(Recipient to, string text, CancellationToken ct)
    {
        logger.LogInformation("Лист покупцеві: {Length} символів", text.Length);
        return Task.CompletedTask;
    }
}

public sealed class RandomCodeSource : IPickupCodeSource
{
    public PickupCode NewCode() => new(RandomNumberGenerator.GetInt32(10_000).ToString("0000"));
}
