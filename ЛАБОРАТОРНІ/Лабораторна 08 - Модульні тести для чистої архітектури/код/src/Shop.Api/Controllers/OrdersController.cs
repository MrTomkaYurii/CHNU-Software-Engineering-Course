using MediatR;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Orders;
using Shop.Domain.Orders;

namespace Shop.Api.Controllers;

public sealed record CancelOrderRequest(string Phone);

/// <summary>Замовлення очима покупця. Контролер не має правил: лише запит, відповідь і код HTTP.</summary>
[ApiController]
[Route("api/orders")]
public sealed class OrdersController(ISender sender) : ControllerBase
{
    /// <summary>201, якщо оформлено; 409 з переліком нестачі, якщо товару бракує.</summary>
    [HttpPost]
    [ProducesResponseType<PlaceOrderResult>(201)]
    [ProducesResponseType(400)]
    [ProducesResponseType(404)]
    [ProducesResponseType<PlaceOrderResult>(409)]
    public async Task<IActionResult> Place(PlaceOrderCommand command, CancellationToken ct)
    {
        var result = await sender.Send(command, ct);
        return result.OrderNumber is null
            ? Conflict(result)
            : CreatedAtAction(nameof(Get), new { number = result.OrderNumber }, result);
    }

    [HttpGet("{number}")]
    [ProducesResponseType<OrderDto>(200)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> Get(string number, [FromQuery] string? phone, CancellationToken ct) =>
        Ok(await sender.Send(new GetOrderQuery(number, phone), ct));

    /// <summary>204, якщо скасовано або вже було скасовано; 409, якщо товар видано.</summary>
    [HttpPost("{number}/cancel")]
    [ProducesResponseType(204)]
    [ProducesResponseType(400)]
    [ProducesResponseType(404)]
    [ProducesResponseType(409)]
    public async Task<IActionResult> Cancel(string number, CancelOrderRequest request, CancellationToken ct)
    {
        var outcome = await sender.Send(new CancelOrderCommand(number, request.Phone), ct);
        return outcome == CancelOutcome.Rejected
            ? Problem("Замовлення вже видане. Оформіть повернення в магазині", statusCode: 409)
            : NoContent();
    }
}
