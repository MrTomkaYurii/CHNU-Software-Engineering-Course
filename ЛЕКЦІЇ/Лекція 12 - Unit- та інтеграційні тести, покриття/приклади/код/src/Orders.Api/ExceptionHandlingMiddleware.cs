using FluentValidation;
using Microsoft.AspNetCore.Mvc;
using Orders.Bll;

namespace Orders.Api;

/// <summary>Єдине місце, де виняток стає відповіддю. Подробиці невідомої помилки назовні не виходять.</summary>
public class ExceptionHandlingMiddleware(RequestDelegate next, ILogger<ExceptionHandlingMiddleware> log)
{
    public async Task InvokeAsync(HttpContext context)
    {
        try { await next(context); }
        catch (Exception e)
        {
            var (status, title) = e switch
            {
                ValidationException => (400, "Хибні дані"),
                NotFoundException => (404, "Не знайдено"),
                RuleViolationException => (409, "Порушено правило"),
                HttpRequestException or TaskCanceledException { InnerException: TimeoutException } => (502, "Банк не відповідає"),
                _ => (500, "Внутрішня помилка")
            };
            if (status == 500) log.LogError(e, "Необроблений виняток");
            context.Response.StatusCode = status;
            await context.Response.WriteAsJsonAsync(new ProblemDetails
            { Status = status, Title = title, Detail = status == 500 ? null : e.Message },
                options: null, contentType: "application/problem+json");
        }
    }
}
