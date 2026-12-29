using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class OrderTests
{
    [Fact]
    public void RegisterPayment_FullAmount_OrderBecomesPaid()
    {
        // Arrange
        var order = new OrderBuilder().Costing(200).Build();
        // Act
        var outcome = order.RegisterPayment(new Payment("op-1", 200, true));
        // Assert
        Assert.Equal(PaymentOutcome.Accepted, outcome);
        Assert.Equal(OrderState.Paid, order.State);
    }

    [Fact]
    public void RegisterPayment_SameOperationTwice_SecondIsDuplicate()
    {
        var order = new OrderBuilder().Build();
        order.RegisterPayment(new Payment("op-1", 200, true));

        var second = order.RegisterPayment(new Payment("op-1", 200, true));

        Assert.Equal(PaymentOutcome.Duplicate, second);
        Assert.Single(order.Payments);
    }

    [Fact]
    public void RegisterPayment_BankRejected_OrderStaysPlaced()
    {
        var order = new OrderBuilder().Build();
        Assert.Equal(PaymentOutcome.Rejected, order.RegisterPayment(new Payment("op-1", 200, false)));
        Assert.Equal(OrderState.Placed, order.State);
    }

    [Fact]
    public void RegisterPayment_WrongAmount_MoneyGoesBack()
    {
        var order = new OrderBuilder().Costing(200).Build();
        Assert.Equal(PaymentOutcome.RefundNeeded, order.RegisterPayment(new Payment("op-1", 199.99m, true)));
    }

    [Fact]
    public void RegisterPayment_AfterCancel_MoneyGoesBack()
    {
        var order = new OrderBuilder().Build();
        order.Cancel();
        Assert.Equal(PaymentOutcome.RefundNeeded, order.RegisterPayment(new Payment("op-1", 200, true)));
        Assert.Equal(OrderState.Cancelled, order.State);
    }

    [Fact]
    public void Cancel_PaidOrder_Throws()
    {
        var order = new OrderBuilder().Paid().Build();
        Assert.Throws<RuleViolationException>(order.Cancel);
    }

    public static TheoryData<int, bool> AroundDeadline => new() { { -1, false }, { 0, true }, { 1, true } };

    [Theory, MemberData(nameof(AroundDeadline))]
    public void Expire_AroundDeadline(int seconds, bool expected)
    {
        var order = new OrderBuilder().ReservedUntil(OrderBuilder.Noon).Build();
        Assert.Equal(expected, order.Expire(OrderBuilder.Noon.AddSeconds(seconds)));
    }

    [Theory]
    [InlineData(0), InlineData(100)]
    public void OrderItem_QuantityOutOfRange_Throws(int quantity) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => new OrderItem("TEA", "Чай", 1, quantity));

    [Theory]
    [InlineData(1), InlineData(99)]
    public void OrderItem_QuantityAtBoundary_Accepted(int quantity) =>
        Assert.Equal(quantity, new OrderItem("TEA", "Чай", 1, quantity).Quantity);

    // Наступні чотири тести з'явилися після мутаційного тестування: без них виживали мутанти
    [Fact]
    public void Total_TwoLines_AddsThemUp()
    {
        var order = new Order("A-1", 1, "+380501234567", OrderBuilder.Noon);
        order.AddItem(new OrderItem("TEA", "Чай", 200, 2));
        order.AddItem(new OrderItem("CUP", "Чашка", 150, 1));
        Assert.Equal(550m, order.Total());
        Assert.Equal(3, order.ToView().Items);
    }

    [Fact]
    public void ChangePhone_PlacedOrder_Changes()
    {
        var order = new OrderBuilder().Build();
        order.ChangePhone("+380671112299");
        Assert.Equal("+380671112299", order.Phone);
    }

    [Fact]
    public void ChangePhone_CancelledOrder_Throws()
    {
        var order = new OrderBuilder().Build();
        order.Cancel();
        Assert.Throws<RuleViolationException>(() => order.ChangePhone("+380671112299"));
    }

    [Fact]
    public void AddItem_FiftyFirst_Throws()
    {
        var order = new Order("A-1", 1, "+380501234567", OrderBuilder.Noon);
        for (int i = 0; i < 50; i++) order.AddItem(new OrderItem($"S{i}", "Товар", 1, 1));
        Assert.Throws<RuleViolationException>(() => order.AddItem(new OrderItem("S50", "Товар", 1, 1)));
    }
}
