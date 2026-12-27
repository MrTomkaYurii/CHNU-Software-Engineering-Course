using System.Diagnostics.CodeAnalysis;
using Orders.Bll;
using Orders.Dal;

namespace Orders.Api;

/// <summary>Режим показу: банк-заглушка й чиста база з одним товаром. Вмикає параметр Demo=true.</summary>
[ExcludeFromCodeCoverage]
public class DemoBank : IPaymentGateway
{
    public Task<string> StartAsync(string orderNumber, decimal amount) => Task.FromResult($"https://bank.test/{orderNumber}");
    public Task RefundAsync(string operationId, decimal amount) => Task.CompletedTask;

    public static async Task PrepareAsync(IServiceProvider services)
    {
        using var scope = services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<OrdersDb>();
        await db.Database.EnsureDeletedAsync();
        await db.Database.EnsureCreatedAsync();
        db.Products.Add(new ProductRow { Sku = "TEA", Name = "Чай", Price = 200, Available = 100 });
        await db.SaveChangesAsync();
    }
}
