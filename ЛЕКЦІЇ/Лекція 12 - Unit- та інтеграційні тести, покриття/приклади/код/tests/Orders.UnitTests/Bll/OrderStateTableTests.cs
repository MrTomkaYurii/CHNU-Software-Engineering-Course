using Orders.Bll;

namespace Orders.UnitTests.Bll;

/// <summary>Таблиця станів: три стани на чотири події, дванадцять клітинок, жодної пропущеної.</summary>
public class OrderStateTableTests
{
    [Theory]
    [InlineData(OrderState.Placed, "pay", "Accepted", OrderState.Paid)]
    [InlineData(OrderState.Placed, "cancel", "ok", OrderState.Cancelled)]
    [InlineData(OrderState.Placed, "phone", "ok", OrderState.Placed)]
    [InlineData(OrderState.Placed, "expire", "True", OrderState.Cancelled)]
    [InlineData(OrderState.Paid, "pay", "RefundNeeded", OrderState.Paid)]
    [InlineData(OrderState.Paid, "cancel", "refused", OrderState.Paid)]
    [InlineData(OrderState.Paid, "phone", "ok", OrderState.Paid)]
    [InlineData(OrderState.Paid, "expire", "False", OrderState.Paid)]
    [InlineData(OrderState.Cancelled, "pay", "RefundNeeded", OrderState.Cancelled)]
    [InlineData(OrderState.Cancelled, "cancel", "refused", OrderState.Cancelled)]
    [InlineData(OrderState.Cancelled, "phone", "refused", OrderState.Cancelled)]
    [InlineData(OrderState.Cancelled, "expire", "False", OrderState.Cancelled)]
    public void Event_InState(OrderState from, string action, string answer, OrderState to)
    {
        var order = In(from);
        Assert.Equal(answer, Do(order, action));
        Assert.Equal(to, order.State);
    }

    private static Order In(OrderState state)
    {
        var order = new OrderBuilder().Build();
        if (state == OrderState.Paid) order.RegisterPayment(new Payment("перша", order.Total(), true));
        if (state == OrderState.Cancelled) order.Cancel();
        return order;
    }

    private static string Do(Order order, string action)
    {
        try
        {
            switch (action)
            {
                case "pay": return order.RegisterPayment(new Payment("друга", order.Total(), true)).ToString();
                case "expire": return order.Expire(order.ReservedUntil).ToString();
                case "cancel": order.Cancel(); break;
                case "phone": order.ChangePhone("+380671112299"); break;
            }
            return "ok";
        }
        catch (RuleViolationException) { return "refused"; }
    }
}
