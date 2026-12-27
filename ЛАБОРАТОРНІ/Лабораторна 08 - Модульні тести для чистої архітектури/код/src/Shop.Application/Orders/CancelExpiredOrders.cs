using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;

namespace Shop.Application.Orders;

/// <summary>ФВ-4.3: фонове завдання. Повертає кількість скасованих замовлень.</summary>
public sealed record CancelExpiredOrdersCommand : IRequest<int>;

public sealed class CancelExpiredOrdersHandler(
    IOrderRepository orders, IStock stock, IUnitOfWork unitOfWork, INotifier notifier, TimeProvider clock)
    : IRequestHandler<CancelExpiredOrdersCommand, int>
{
    public async Task<int> Handle(CancelExpiredOrdersCommand command, CancellationToken ct)
    {
        var cancelled = 0;
        foreach (var number in await orders.ExpiredAsync(clock.GetUtcNow(), ct))
        {
            var order = await orders.FindAsync(number, ct);
            if (order is null || !order.Expire(clock.GetUtcNow()))
                continue;
            await stock.ReleaseAsync(number, ct);
            try
            {
                await unitOfWork.SaveChangesAsync(ct);
            }
            catch (ConcurrencyException)
            {
                continue;                                                      // інший сервер устиг раніше
            }
            await notifier.SendAsync(order.Recipient,
                $"Замовлення {number} скасовано: оплати не було 30 хвилин", ct);
            cancelled++;
        }
        return cancelled;
    }
}
