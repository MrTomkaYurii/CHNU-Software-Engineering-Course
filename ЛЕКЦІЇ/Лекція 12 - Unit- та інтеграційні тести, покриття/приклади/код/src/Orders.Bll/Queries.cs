namespace Orders.Bll;

public record OrderView(string Number, string State, decimal Total, int Items, string Phone);

/// <summary>Запит у стилі CQRS: читання відділено від команд. Бібліотека для цього не потрібна.</summary>
public record GetOrder(string Number);

public interface IQueryHandler<TQuery, TResult> { Task<TResult?> HandleAsync(TQuery query); }

public class GetOrderHandler(IOrderRepository orders) : IQueryHandler<GetOrder, OrderView>
{
    public async Task<OrderView?> HandleAsync(GetOrder query) =>
        await orders.FindAsync(query.Number) is { } order ? order.ToView() : null;
}

public static class Mapping
{
    /// <summary>Телефон у відповіді приховуємо, окрім двох останніх цифр.</summary>
    public static OrderView ToView(this Order o) => new(o.Number, o.State.ToString(), o.Total(),
        o.Items.Sum(i => i.Quantity), "***" + o.Phone[^2..]);
}
