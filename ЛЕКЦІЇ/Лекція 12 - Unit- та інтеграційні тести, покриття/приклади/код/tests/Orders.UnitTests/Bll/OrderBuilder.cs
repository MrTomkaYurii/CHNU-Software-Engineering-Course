using Orders.Bll;

namespace Orders.UnitTests.Bll;

/// <summary>Будівник: тест називає лише те, що для нього важливе, решта має звичні значення.</summary>
public class OrderBuilder
{
    public static readonly DateTimeOffset Noon = new(2026, 3, 10, 12, 0, 0, TimeSpan.Zero);
    private DateTimeOffset until = Noon.AddMinutes(30);
    private decimal price = 200m;
    private int quantity = 1;
    private bool paid;

    public OrderBuilder Costing(decimal value) { price = value; return this; }
    public OrderBuilder Quantity(int value) { quantity = value; return this; }
    public OrderBuilder ReservedUntil(DateTimeOffset value) { until = value; return this; }
    public OrderBuilder Paid() { paid = true; return this; }

    public Order Build()
    {
        var order = new Order("A-1", 1, "+380501234567", until);
        order.AddItem(new OrderItem("TEA", "Чай", price, quantity));
        if (paid) order.RegisterPayment(new Payment("op-0", order.Total(), true));
        return order;
    }
}
