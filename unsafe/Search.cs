using Microsoft.AspNetCore.Mvc;
using Npgsql;

namespace Shop.Api;

/// Навмисно вразливий код: його бачить лише завдання codeql, до програми він не входить.
[ApiController, Route("search")]
public class SearchController(IConfiguration settings) : ControllerBase
{
    [HttpGet]
    public async Task<object?> Find(string name)
    {
        await using var c = new NpgsqlConnection(settings.GetConnectionString("Shop"));
        await c.OpenAsync();
        await using var command = new NpgsqlCommand("select sku from products where name = '" + name + "'", c);
        return await command.ExecuteScalarAsync();
    }
}
