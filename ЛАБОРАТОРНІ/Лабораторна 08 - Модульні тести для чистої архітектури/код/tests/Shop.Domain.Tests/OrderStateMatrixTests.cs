using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Tests;
using static Shop.Domain.Orders.OrderState;

namespace Shop.Domain.Tests;

/// <summary>Матриця «стан × подія» з лекції 7: кожна подія в кожному стані.</summary>
public class OrderStateMatrixTests
{
    public static TheoryData<OrderState, string, OrderState> Matrix => new()
    {
        //  було        подія      стало
        { Placed,    "оплачено", Paid },
        { Placed,    "зібрано",  Placed },
        { Placed,    "строк",    Cancelled },
        { Placed,    "видати",   Placed },
        { Paid,      "оплачено", Paid },
        { Paid,      "зібрано",  Ready },
        { Paid,      "строк",    Paid },
        { Paid,      "видати",   Paid },
        { Ready,     "оплачено", Ready },
        { Ready,     "зібрано",  Ready },
        { Ready,     "строк",    Ready },
        { Ready,     "видати",   Issued },
        { Issued,    "оплачено", Issued },
        { Issued,    "зібрано",  Issued },
        { Issued,    "строк",    Issued },
        { Issued,    "видати",   Issued },
        { Cancelled, "оплачено", Cancelled },
        { Cancelled, "зібрано",  Cancelled },
        { Cancelled, "строк",    Cancelled },
        { Cancelled, "видати",   Cancelled },
    };

    [Theory]
    [MemberData(nameof(Matrix))]
    public void Event_InEveryState_GivesExpectedState(
        OrderState before, string happened, OrderState after)
    {
        var order = Make.InState(before);

        Fire(order, happened);

        order.State.Should().Be(after);
    }

    [Fact]
    public void Payment_AfterCancellation_NeedsRefund()
    {
        var order = Make.InState(Cancelled);

        var outcome = order.RegisterPayment(Make.Approved("late"));

        outcome.Should().Be(PaymentOutcome.RefundNeeded);          // ФВ-5.4
    }

    private static void Fire(Order order, string happened)
    {
        try
        {
            switch (happened)
            {
                case "оплачено": order.RegisterPayment(Make.Approved("other")); break;
                case "зібрано": order.MarkReady(); break;
                case "строк": order.Expire(Make.Noon.AddHours(1)); break;
                case "видати": order.Issue(1, "0427", Make.Noon); break;
                default: throw new ArgumentOutOfRangeException(nameof(happened));
            }
        }
        catch (DomainException)
        {
            // відмова: далі перевіряємо, що стан не змінився
        }
    }
}
