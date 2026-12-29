using System.Collections.Concurrent;

namespace Shop.Api;

public record Goods(int Id, string Name, decimal Price);

/// <summary>Замовлення в пам'яті: для дослідів лекції бази не треба.</summary>
public class OrderBook
{
    private readonly ConcurrentDictionary<int, OrderView> orders = new();
    private int last = 1041;
    public Goods[] Goods { get; } = [new(1, "Чашка", 145), new(2, "Чайник", 620), new(3, "Термос", 480)];

    public OrderView? Add(NewOrder request)
    {
        if (request.Quantity is < 1 or > 20 || Goods.FirstOrDefault(g => g.Id == request.GoodsId) is not { } goods) return null;
        var order = new OrderView(Interlocked.Increment(ref last), "оформлене", goods.Price * request.Quantity);
        orders[order.Number] = order;
        return order;
    }
    public OrderView? Find(int number) => orders.GetValueOrDefault(number);
}
