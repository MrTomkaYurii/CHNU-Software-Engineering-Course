using FluentValidation;
using Microsoft.AspNetCore.Diagnostics;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Common;
using Shop.Domain.Common;

namespace Shop.Api.Infrastructure;

/// <summary>Єдине місце, де винятки ядра стають кодами HTTP.</summary>
public sealed class ShopExceptionHandler(IProblemDetailsService problems) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext context, Exception exception, CancellationToken ct)
    {
        if (ToProblem(exception) is not { } problem)
            return false;                                      // невідомий виняток: стандартний 500
        context.Response.StatusCode = problem.Status!.Value;
        return await problems.TryWriteAsync(new ProblemDetailsContext { HttpContext = context, ProblemDetails = problem });
    }

    public static ProblemDetails? ToProblem(Exception exception) => exception switch
    {
        ValidationException e => new ValidationProblemDetails(
            e.Errors.GroupBy(f => f.PropertyName).ToDictionary(g => g.Key, g => g.Select(f => f.ErrorMessage).ToArray()))
            { Status = 400, Title = "Запит містить помилки" },
        NotFoundException e => new ProblemDetails { Status = 404, Title = "Не знайдено", Detail = e.Message },
        DomainException e => new ProblemDetails { Status = 409, Title = "Правило порушено", Detail = e.Message },
        ConcurrencyException e => new ProblemDetails { Status = 409, Title = "Одночасна зміна", Detail = e.Message },
        _ => null
    };
}
