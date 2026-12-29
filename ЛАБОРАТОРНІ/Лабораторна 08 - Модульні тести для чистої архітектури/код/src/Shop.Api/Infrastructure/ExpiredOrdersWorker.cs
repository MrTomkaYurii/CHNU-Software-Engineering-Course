using MediatR;
using Shop.Application.Orders;

namespace Shop.Api.Infrastructure;

/// <summary>Щохвилини скасовує неоплачені замовлення (ФВ-4.3). Правило живе в ядрі, тут лише розклад.</summary>
public sealed class ExpiredOrdersWorker(
    IServiceScopeFactory scopes, TimeProvider clock, ILogger<ExpiredOrdersWorker> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken ct)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(1), clock);
        while (await timer.WaitForNextTickAsync(ct))
        {
            try
            {
                using var scope = scopes.CreateScope();
                var count = await scope.ServiceProvider.GetRequiredService<ISender>()
                    .Send(new CancelExpiredOrdersCommand(), ct);
                if (count > 0)
                    logger.LogInformation("Скасовано прострочених замовлень: {Count}", count);
            }
            catch (Exception e) when (e is not OperationCanceledException)
            {
                logger.LogError(e, "Фонове скасування не вдалося, спробуємо за хвилину");
            }
        }
    }
}
