using Shop.Application.Orders;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Application.Tests;

public class OrderMappingTests
{
    [Fact]
    public void ToDto_PaidOrder_CopiesEveryField()
    {
        var order = Make.InState(OrderState.Paid);

        var dto = order.ToDto();

        dto.Should().BeEquivalentTo(new OrderDto(
            "Z-0001", 1, "Paid", "Олена", 200m, Make.Noon.AddMinutes(30), "0427",
            [new OrderItemDto("TEA-01", "Чай карпатський", 100m, 2, 200m)]));
    }

    [Fact]
    public void ToDto_UnpaidOrder_HasNoCode() =>
        Make.Placed().ToDto().PickupCode.Should().BeNull();

    [Fact]
    public void OrderDto_HasNoContactData() =>
        typeof(OrderDto).GetProperties().Select(p => p.Name)
            .Should().NotContain(["Phone", "Email", "Payments"]);
}
