using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Orders.Bll;

namespace Orders.Api;

public record PhoneChange([Required, RegularExpression(@"^\+380\d{9}$")] string Phone);
public record BankMessage(string OperationId, decimal Amount, bool Approved);

[ApiController, Route("orders")]
public class OrdersController(OrderService service, IQueryHandler<GetOrder, OrderView> query, IOrderRepository orders)
    : ControllerBase
{
    [HttpPost]
    public async Task<ActionResult<PlaceResult>> Create(NewOrder request)
    {
        var result = await service.PlaceAsync(request);
        if (result.Number is null) return Conflict(result);
        return CreatedAtAction(nameof(Get), new { number = result.Number }, result);
    }

    [HttpGet("{number}")]
    public async Task<ActionResult<OrderView>> Get(string number) =>
        await query.HandleAsync(new GetOrder(number)) is { } view ? view : NotFound();

    [HttpPut("{number}/phone")]
    public async Task<IActionResult> ChangePhone(string number, PhoneChange body)
    {
        await service.ChangePhoneAsync(number, body.Phone);
        return NoContent();
    }

    [HttpPost("{number}/payments")]
    public async Task<ActionResult<string>> Pay(string number, BankMessage m) =>
        (await service.ConfirmPaymentAsync(number, new Payment(m.OperationId, m.Amount, m.Approved))).ToString();

    [HttpDelete("{number}")]
    public async Task<IActionResult> Cancel(string number)
    {
        await service.CancelAsync(number);
        return NoContent();
    }

    [HttpGet, Authorize(Roles = "Admin")]
    public async Task<IEnumerable<OrderView>> OfStore(int storeId) =>
        (await orders.OfStoreAsync(storeId)).Select(o => o.ToView());
}
