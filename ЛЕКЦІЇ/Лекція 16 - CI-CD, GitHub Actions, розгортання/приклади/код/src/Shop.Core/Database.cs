using Npgsql;

namespace Shop.Core;

public record Product(string Sku, string Name, decimal Price);
public record OrderRequest(string Phone, string Sku, int Quantity);
public record Order(int Id, string Phone, string Sku, int Quantity, string Status);

/// Уся робота з PostgreSQL. Рядок з'єднання приходить ззовні: у коді немає ні адреси, ні пароля.
public class Database(string connection)
{
    private readonly NpgsqlDataSource source = NpgsqlDataSource.Create(connection);

    public async Task PrepareAsync()
    {
        // Кілька копій API можуть стартувати водночас: таблиці створює лише та, що взяла замок.
        await using var c = await source.OpenConnectionAsync();
        await Run(c, "select pg_advisory_lock(15)");
        await Run(c, """
            create table if not exists products(sku text primary key, name text not null, price numeric not null);
            create table if not exists orders(id serial primary key, phone text not null, sku text not null references products,
                                              quantity int not null, status text not null);
            insert into products values ('TEA', 'Чай', 95), ('CUP', 'Чашка', 180), ('POT', 'Чайник', 1250) on conflict do nothing;
            """);
        await Run(c, "select pg_advisory_unlock(15)");
    }

    public async Task<bool> IsAliveAsync(CancellationToken stop)
    {
        try
        {
            await using var command = source.CreateCommand("select 1");
            return await command.ExecuteScalarAsync(stop) is 1;
        }
        catch (Exception e) when (e is NpgsqlException or TimeoutException) { return false; }
    }

    public async Task<List<Product>> CatalogAsync()
    {
        await using var command = source.CreateCommand("select sku, name, price from products order by price");
        await using var reader = await command.ExecuteReaderAsync();
        var result = new List<Product>();
        while (await reader.ReadAsync()) result.Add(new(reader.GetString(0), reader.GetString(1), reader.GetDecimal(2)));
        return result;
    }

    public async Task<int?> AddOrderAsync(OrderRequest r)
    {
        await using var command = source.CreateCommand("""
            insert into orders(phone, sku, quantity, status) select $1, sku, $3, 'нове' from products where sku = $2 returning id
            """);
        command.Parameters.AddWithValue(r.Phone);
        command.Parameters.AddWithValue(r.Sku);
        command.Parameters.AddWithValue(r.Quantity);
        return (int?)await command.ExecuteScalarAsync();
    }

    public async Task<Order?> FindOrderAsync(int id)
    {
        await using var command = source.CreateCommand("select id, phone, sku, quantity, status from orders where id = $1");
        command.Parameters.AddWithValue(id);
        await using var r = await command.ExecuteReaderAsync();
        return await r.ReadAsync() ? new(r.GetInt32(0), r.GetString(1), r.GetString(2), r.GetInt32(3), r.GetString(4)) : null;
    }

    public async Task SetStatusAsync(int id, string status)
    {
        await using var command = source.CreateCommand("update orders set status = $2 where id = $1");
        command.Parameters.AddWithValue(id);
        command.Parameters.AddWithValue(status);
        await command.ExecuteNonQueryAsync();
    }

    private static async Task Run(NpgsqlConnection c, string sql)
    {
        await using var command = new NpgsqlCommand(sql, c);
        await command.ExecuteNonQueryAsync();
    }
}
