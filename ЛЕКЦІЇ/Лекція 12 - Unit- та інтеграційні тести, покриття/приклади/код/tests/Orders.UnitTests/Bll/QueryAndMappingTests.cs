using Moq;
using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class QueryAndMappingTests
{
    [Fact]
    public async Task GetOrder_Existing_ReturnsView()
    {
        var orders = Mock.Of<IOrderRepository>(r => r.FindAsync("A-1") == Task.FromResult<Order?>(new OrderBuilder().Quantity(2).Build()));
        var view = await new GetOrderHandler(orders).HandleAsync(new GetOrder("A-1"));
        Assert.Equal(new OrderView("A-1", "Placed", 400m, 2, "***67"), view);
    }

    [Fact]
    public async Task GetOrder_Missing_ReturnsNull() =>
        Assert.Null(await new GetOrderHandler(Mock.Of<IOrderRepository>()).HandleAsync(new GetOrder("NOPE")));
}
