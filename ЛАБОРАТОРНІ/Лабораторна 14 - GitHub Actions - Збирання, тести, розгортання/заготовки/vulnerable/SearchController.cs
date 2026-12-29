using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Shop.Infrastructure.Persistence;

namespace Shop.Api.Controllers;

/// <summary>НАВМИСНО ВРАЗЛИВИЙ приклад для кроку 12. До main потрапити не повинен.</summary>
[ApiController]
[Route("api/search")]
public sealed class SearchController(ShopDbContext db) : ControllerBase
{
    [HttpGet]
    public async Task<IActionResult> Find([FromQuery] string name, CancellationToken ct)
    {
        var sql = "SELECT * FROM \"Products\" WHERE \"Name\" LIKE '%" + name + "%'";
        var found = await db.Products.FromSqlRaw(sql).AsNoTracking().ToListAsync(ct);
        return Ok(found.Select(p => new { p.Sku, p.Name }));
    }
}
