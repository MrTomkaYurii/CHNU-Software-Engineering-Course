using Shop.Domain.Common;
using Shop.Domain.Orders;

namespace Shop.Tests;

/// <summary>Готові об'єкти для тестів. Тест називає лише те, що для нього важливе.</summary>
public static class Make
{
    public static readonly DateTimeOffset Noon =
        new(2026, 10, 12, 12, 0, 0, TimeSpan.FromHours(3));

    public static readonly PhoneNumber Phone = PhoneNumber.Parse("+380501234567");

    public static OrderItem Item(
        string sku = "TEA-01", decimal price = 100, int quantity = 2) =>
        new(sku, "Чай карпатський", new Money(price), quantity);

    /// <summary>Замовлення на 200 грн, оформлене о 12:00 у магазині № 1.</summary>
    public static Order Placed(params OrderItem[] items) =>
        Order.Place("Z-0001", 1, new Recipient("Олена", Phone, "olena@example.com"),
            items.Length > 0 ? items : [Item()], Noon);

    public static Payment Approved(string operation = "op-1", decimal amount = 200) =>
        new(operation, new Money(amount), Approved: true);

    public static Payment Declined(string operation = "op-1") =>
        new(operation, new Money(200), Approved: false);

    /// <summary>Замовлення в потрібному стані, доведене туди справжніми методами.</summary>
    public static Order InState(OrderState state)
    {
        var order = Placed();
        switch (state)
        {
            case OrderState.Placed:
                break;
            case OrderState.Cancelled:
                order.Cancel();
                break;
            case OrderState.Paid:
                order.RegisterPayment(Approved());
                order.AssignCode(new PickupCode("0427"));
                break;
            case OrderState.Ready:
                order = InState(OrderState.Paid);
                order.MarkReady();
                break;
            case OrderState.Issued:
                order = InState(OrderState.Ready);
                order.Issue(1, "0427", Noon);
                break;
            default:
                throw new ArgumentOutOfRangeException(nameof(state), state, null);
        }
        return order;
    }
}
