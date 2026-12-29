using Shop.Application.Abstractions;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>Код, неповторний серед невиданих замовлень магазину (ФВ-8.1).</summary>
public sealed class PickupCodes(IPickupCodeSource source, IOrderRepository orders)
{
    public const int MaxTries = 1000;

    public async Task<PickupCode> NextAsync(int storeId, CancellationToken ct)
    {
        for (var i = 0; i < MaxTries; i++)
        {
            var code = source.NewCode();
            if (!await orders.IsCodeInUseAsync(storeId, code, ct))
                return code;
        }
        throw new InvalidOperationException("Вільний код видачі не знайдено");
    }
}
