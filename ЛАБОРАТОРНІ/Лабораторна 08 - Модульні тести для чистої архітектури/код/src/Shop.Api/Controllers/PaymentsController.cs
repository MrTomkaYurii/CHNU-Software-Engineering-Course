using System.Security.Cryptography;
using System.Text;
using MediatR;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Orders;

namespace Shop.Api.Controllers;

/// <summary>Сюди банк повідомляє про оплату. Чужих відсіює ключ у заголовку X-Bank-Key.</summary>
[ApiController]
[Route("api/payments")]
public sealed class PaymentsController(ISender sender, IConfiguration config) : ControllerBase
{
    [HttpPost]
    [ProducesResponseType(200)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> Confirm(
        ConfirmPaymentCommand command, [FromHeader(Name = "X-Bank-Key")] string? key, CancellationToken ct)
    {
        var expected = config["Bank:CallbackKey"];
        if (string.IsNullOrEmpty(expected) || !SameText(key ?? "", expected))
            return Unauthorized();
        return Ok(new { outcome = (await sender.Send(command, ct)).ToString() });
    }

    private static bool SameText(string a, string b) =>
        CryptographicOperations.FixedTimeEquals(Encoding.UTF8.GetBytes(a), Encoding.UTF8.GetBytes(b));
}

public sealed record BankFormRequest(string OrderNumber, decimal Amount, bool Approve);

/// <summary>Імітація сервера банку для навчальної сторінки bank.html. Працює лише в розробці.</summary>
[ApiController]
[Route("bank-simulator")]
[ApiExplorerSettings(IgnoreApi = true)]
public sealed class BankSimulatorController(ISender sender, IHostEnvironment environment) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Pay(BankFormRequest request, CancellationToken ct)
    {
        if (!environment.IsDevelopment())
            return NotFound();
        var command = new ConfirmPaymentCommand(
            request.OrderNumber, $"op-{Guid.NewGuid():N}", request.Amount, request.Approve);
        return Ok(new { outcome = (await sender.Send(command, ct)).ToString() });
    }
}
