using MediatR;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Abstractions;
using Shop.Application.Orders;
using Shop.Domain.Orders;

namespace Shop.Api.Controllers;

public sealed record IssueRequest(string Code);

/// <summary>Замовлення очима касира. Магазин береться з токена, тож чужого касир не бачить (НФВ-4).</summary>
[ApiController]
[Route("api/store/orders")]
[Authorize(Roles = "Cashier")]
[ProducesResponseType(401)]
[ProducesResponseType(403)]
public sealed class StoreController(ISender sender) : ControllerBase
{
    private int StoreId => int.Parse(User.FindFirst(TokenClaims.Store)!.Value);

    [HttpGet]
    [ProducesResponseType<IReadOnlyList<StoreOrderDto>>(200)]
    public async Task<ActionResult<IReadOnlyList<StoreOrderDto>>> List(CancellationToken ct) =>
        Ok(await sender.Send(new GetStoreOrdersQuery(StoreId), ct));

    [HttpPost("{number}/ready")]
    [ProducesResponseType(204)]
    [ProducesResponseType(404)]
    [ProducesResponseType(409)]
    public async Task<IActionResult> MarkReady(string number, CancellationToken ct)
    {
        await sender.Send(new MarkReadyCommand(number, StoreId), ct);
        return NoContent();
    }

    [HttpPost("{number}/issue")]
    [ProducesResponseType(204)]
    [ProducesResponseType(400)]
    [ProducesResponseType(404)]
    [ProducesResponseType(409)]
    public async Task<IActionResult> Issue(string number, IssueRequest request, CancellationToken ct)
    {
        var outcome = await sender.Send(new IssueOrderCommand(number, StoreId, request.Code), ct);
        return outcome == IssueOutcome.Issued ? NoContent() : Problem(Explain(outcome), statusCode: 409);
    }

    private static string Explain(IssueOutcome outcome) => outcome switch
    {
        IssueOutcome.WrongStore => "Замовлення чекає в іншому магазині",
        IssueOutcome.NotReady => "Замовлення ще не зібране",
        IssueOutcome.AlreadyIssued => "Замовлення вже видане",
        IssueOutcome.WrongCode => "Код не збігається, попросіть повторити",
        IssueOutcome.CodeLocked => "Три хибні коди. Знайдіть замовлення за телефоном і перевірте документ",
        _ => throw new ArgumentOutOfRangeException(nameof(outcome), outcome, null)
    };
}
