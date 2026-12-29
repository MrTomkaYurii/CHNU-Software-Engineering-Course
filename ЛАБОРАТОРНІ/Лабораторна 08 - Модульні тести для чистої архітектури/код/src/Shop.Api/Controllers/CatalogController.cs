using MediatR;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Catalog;

namespace Shop.Api.Controllers;

public sealed record ChangePriceRequest(decimal Price);

[ApiController]
[Route("api/catalog")]
public sealed class CatalogController(ISender sender) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<CatalogItemDto>>> Get(int storeId = 1, CancellationToken ct = default) =>
        Ok(await sender.Send(new GetCatalogQuery(storeId), ct));

    [HttpPut("{sku}/price")]
    [Authorize(Roles = "Manager")]
    [ProducesResponseType(204)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(403)]
    [ProducesResponseType(404)]
    public async Task<IActionResult> ChangePrice(string sku, ChangePriceRequest request, CancellationToken ct)
    {
        await sender.Send(new ChangePriceCommand(sku, request.Price, User.Identity?.Name ?? ""), ct);
        return NoContent();
    }
}
