using MediatR;
using Microsoft.Extensions.Logging;

namespace Shop.Application.Common;

/// <summary>Крок конвеєра: записує в журнал запити, довші за межу.</summary>
public sealed class SlowRequestBehavior<TRequest, TResponse>(
    TimeProvider clock, ILogger<SlowRequestBehavior<TRequest, TResponse>> logger)
    : IPipelineBehavior<TRequest, TResponse> where TRequest : notnull
{
    public static readonly TimeSpan Limit = TimeSpan.FromMilliseconds(500);

    public async Task<TResponse> Handle(
        TRequest request, RequestHandlerDelegate<TResponse> next, CancellationToken ct)
    {
        var started = clock.GetTimestamp();
        var response = await next(ct);
        var elapsed = clock.GetElapsedTime(started);
        if (elapsed > Limit)
            logger.LogWarning("Повільний запит {Request}: {Elapsed} мс",
                typeof(TRequest).Name, elapsed.TotalMilliseconds);
        return response;
    }
}
