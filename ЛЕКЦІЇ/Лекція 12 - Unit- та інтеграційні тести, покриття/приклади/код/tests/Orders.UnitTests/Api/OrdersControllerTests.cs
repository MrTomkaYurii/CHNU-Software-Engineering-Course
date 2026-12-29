using Microsoft.AspNetCore.Mvc;
using Moq;
using Orders.Api;
using Orders.Bll;

namespace Orders.UnitTests.Api;

/// <summary>Модульний тест контролера бачить лише тіло методу: ні маршрутів, ні прав, ні перевірки моделі.</summary>
public class OrdersControllerTests
{
    private readonly Mock<IQueryHandler<GetOrder, OrderView>> query = new();
    private OrdersController Controller => new(null!, query.Object, Mock.Of<IOrderRepository>());

    [Fact]
    public async Task Get_Existing_ReturnsView()
    {
        var view = new OrderView("A-1", "Placed", 200, 1, "***67");
        query.Setup(q => q.HandleAsync(new GetOrder("A-1"))).ReturnsAsync(view);
        Assert.Equal(view, (await Controller.Get("A-1")).Value);
    }

    [Fact]
    public async Task Get_Missing_ReturnsNotFound() =>
        Assert.IsType<NotFoundResult>((await Controller.Get("NOPE")).Result);
}
