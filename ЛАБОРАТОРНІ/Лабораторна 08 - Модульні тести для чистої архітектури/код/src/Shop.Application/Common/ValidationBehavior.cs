using FluentValidation;
using MediatR;

namespace Shop.Application.Common;

/// <summary>Крок конвеєра: хибний запит не доходить до обробника.</summary>
public sealed class ValidationBehavior<TRequest, TResponse>(IEnumerable<IValidator<TRequest>> validators)
    : IPipelineBehavior<TRequest, TResponse> where TRequest : notnull
{
    public async Task<TResponse> Handle(
        TRequest request, RequestHandlerDelegate<TResponse> next, CancellationToken ct)
    {
        var failures = validators
            .Select(v => v.Validate(request))
            .SelectMany(r => r.Errors)
            .ToList();
        if (failures.Count > 0)
            throw new ValidationException(failures);
        return await next(ct);
    }
}
