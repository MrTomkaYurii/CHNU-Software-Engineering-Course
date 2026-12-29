using Microsoft.AspNetCore.Http.HttpResults;

namespace Shop.Api;

/// <summary>Нове замовлення з полиці крамниці.</summary>
/// <param name="Shop">Крамниця, де покупець забере товар: «Центр», «Північ» або «Вокзал».</param>
/// <param name="GoodsId">Номер товару з каталогу.</param>
/// <param name="Quantity">Кількість, від 1 до 20.</param>
public record NewOrder(string Shop, int GoodsId, int Quantity);

/// <summary>Замовлення так, як його бачить покупець.</summary>
/// <param name="Number">Номер замовлення.</param>
/// <param name="Status">Стан: оформлене, оплачене, готове, видане, скасоване, повернене.</param>
/// <param name="Total">Сума до сплати, грн.</param>
public record OrderView(int Number, string Status, decimal Total);

public static class OrderEndpoints
{
    /// <summary>Каталог товарів</summary>
    public static IEnumerable<Goods> Catalog(OrderBook book) => book.Goods;

    /// <summary>Оформити замовлення</summary>
    /// <remarks>Товар відкладають на 24 години. Код видачі надходить окремим повідомленням.</remarks>
    /// <response code="201">Замовлення створено, адреса в заголовку Location.</response>
    /// <response code="400">Немає такого товару або кількість поза межами 1–20.</response>
    public static async Task<Results<Created<OrderView>, BadRequest<string>>> CreateAsync(
        NewOrder request, OrderBook book, ReceiptClient receipts, ILogger<OrderBook> log, CancellationToken stop)
    {
        if (book.Add(request) is not { } order) return TypedResults.BadRequest("Немає такого товару або хибна кількість");
        log.LogInformation("Оформлено замовлення {OrderNumber} у крамниці {Shop} на {Total} грн", order.Number, request.Shop, order.Total);
        await receipts.IssueAsync(order, stop);
        return TypedResults.Created($"/api/v2/orders/{order.Number}", order);
    }

    /// <summary>Знайти замовлення за номером</summary>
    /// <response code="404">Замовлення з таким номером немає.</response>
    public static Results<Ok<OrderView>, NotFound> Find(int number, OrderBook book) =>
        book.Find(number) is { } order ? TypedResults.Ok(order) : TypedResults.NotFound();

    /// <summary>Знайти замовлення (стара відповідь, без суми)</summary>
    public static Results<Ok<string>, NotFound> FindOld(int number, OrderBook book) =>
        book.Find(number) is { } order ? TypedResults.Ok(order.Status) : TypedResults.NotFound();

    /// <summary>Позначає адресу застарілою: в описі OpenAPI і в кожній відповіді.</summary>
    public static RouteHandlerBuilder WithSunset(this RouteHandlerBuilder route, DateTimeOffset deprecated, DateTimeOffset sunset, string successor) => route
        .AddOpenApiOperationTransformer((operation, _, _) => { operation.Deprecated = true; return Task.CompletedTask; })
        .AddEndpointFilter(async (context, next) =>
        {
            var headers = context.HttpContext.Response.Headers;
            headers["Deprecation"] = $"@{deprecated.ToUnixTimeSeconds()}";                // RFC 9745
            headers["Sunset"] = sunset.ToString("R");                                     // RFC 8594
            headers.Link = $"<{successor.Replace("{number}", $"{context.HttpContext.GetRouteValue("number")}")}>; rel=\"successor-version\"";
            return await next(context);
        });
}
