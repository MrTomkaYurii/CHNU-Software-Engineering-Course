using Shop.Domain.Catalog;
using Shop.Domain.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Abstractions;

// Порти: інтерфейси, яких потребує ядро. Реалізації живуть у Shop.Infrastructure.

public interface IOrderRepository
{
    Task<string> NextNumberAsync(CancellationToken ct);
    void Add(Order order);
    Task<Order?> FindAsync(string number, CancellationToken ct);
    Task<IReadOnlyList<Order>> ActiveInStoreAsync(int storeId, CancellationToken ct);
    Task<IReadOnlyList<string>> ExpiredAsync(DateTimeOffset now, CancellationToken ct);
    Task<bool> IsCodeInUseAsync(int storeId, PickupCode code, CancellationToken ct);
}

public interface IProductRepository
{
    Task<Product?> FindAsync(string sku, CancellationToken ct);
    Task<IReadOnlyList<Product>> ListAsync(CancellationToken ct);
}

public sealed record Shortage(string Sku, int Available);

public interface IStock
{
    /// <summary>Резервує все або нічого. Порожній список означає успіх (ФВ-4.4).</summary>
    Task<IReadOnlyList<Shortage>> TryReserveAsync(
        string orderNumber, int storeId, IReadOnlyList<OrderItem> items, CancellationToken ct);

    Task ReleaseAsync(string orderNumber, CancellationToken ct);

    /// <summary>Артикул і залишок у магазині.</summary>
    Task<IReadOnlyDictionary<string, int>> LeftAsync(int storeId, CancellationToken ct);
}

/// <summary>Зберігає всі зміни однією транзакцією.</summary>
public interface IUnitOfWork
{
    Task SaveChangesAsync(CancellationToken ct);
}

public interface IPaymentGateway
{
    /// <summary>Повертає адресу сторінки банку. Якщо банк мовчить, кидає TimeoutException.</summary>
    Task<string> StartAsync(string orderNumber, Money amount, CancellationToken ct);

    Task RefundAsync(string operationId, Money amount, CancellationToken ct);
}

public interface INotifier
{
    Task SendAsync(Recipient to, string text, CancellationToken ct);
}

public interface IPickupCodeSource
{
    PickupCode NewCode();
}
