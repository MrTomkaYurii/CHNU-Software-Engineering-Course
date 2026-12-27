using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Application.Orders;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Application.Tests;

public class GetOrderHandlerTests
{
    private readonly Mock<IOrderRepository> orders = new();
    private readonly GetOrderHandler sut;

    public GetOrderHandlerTests()
    {
        orders.Setup(o => o.FindAsync("Z-0001", It.IsAny<CancellationToken>()))
            .ReturnsAsync(Make.InState(OrderState.Paid));
        sut = new GetOrderHandler(orders.Object);
    }

    [Fact]
    public async Task Handle_OwnOrder_ReturnsDto()
    {
        var dto = await sut.Handle(
            new GetOrderQuery("Z-0001", "+380 50 123 45 67"), CancellationToken.None);

        dto.Number.Should().Be("Z-0001");
        dto.PickupCode.Should().Be("0427");
    }

    [Theory]
    [InlineData("Z-0001", "+380509999999")]                        // чужий телефон
    [InlineData("Z-0001", null)]                                   // без телефону
    [InlineData("Z-9999", "+380501234567")]                        // немає замовлення
    public async Task Handle_ForeignOrMissing_LooksTheSame(string number, string? phone)
    {
        var act = () => sut.Handle(new GetOrderQuery(number, phone), CancellationToken.None);

        await act.Should().ThrowAsync<NotFoundException>();
    }
}
