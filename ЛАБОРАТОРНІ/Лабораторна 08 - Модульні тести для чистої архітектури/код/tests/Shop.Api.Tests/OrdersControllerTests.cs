using MediatR;
using Microsoft.AspNetCore.Mvc;
using Shop.Api.Controllers;
using Shop.Application.Abstractions;
using Shop.Application.Orders;
using Shop.Domain.Orders;

namespace Shop.Api.Tests;

public class OrdersControllerTests
{
    private readonly Mock<ISender> sender = new();
    private readonly OrdersController sut;

    public OrdersControllerTests() => sut = new OrdersController(sender.Object);

    [Fact]
    public async Task Place_OrderCreated_Returns201WithAddress()
    {
        var command = new PlaceOrderCommand(1, "Олена", "+380501234567", "o@example.com", []);
        var answer = new PlaceOrderResult("Z-0001", "/bank", []);
        sender.Setup(s => s.Send(command, It.IsAny<CancellationToken>())).ReturnsAsync(answer);

        var result = await sut.Place(command, CancellationToken.None);

        var created = result.Should().BeOfType<CreatedAtActionResult>().Subject;
        created.ActionName.Should().Be(nameof(OrdersController.Get));
        created.RouteValues!["number"].Should().Be("Z-0001");
        created.Value.Should().Be(answer);
    }

    [Fact]
    public async Task Place_Shortage_Returns409WithList()
    {
        var command = new PlaceOrderCommand(1, "Олена", "+380501234567", "o@example.com", []);
        var answer = new PlaceOrderResult(null, null, [new Shortage("TEA-01", 1)]);
        sender.Setup(s => s.Send(command, It.IsAny<CancellationToken>())).ReturnsAsync(answer);

        var result = await sut.Place(command, CancellationToken.None);

        result.Should().BeOfType<ConflictObjectResult>().Which.Value.Should().Be(answer);
    }

    [Theory]
    [InlineData(CancelOutcome.Cancelled, 204)]
    [InlineData(CancelOutcome.AlreadyCancelled, 204)]
    [InlineData(CancelOutcome.Rejected, 409)]
    public async Task Cancel_EachOutcome_HasOwnStatus(CancelOutcome outcome, int status)
    {
        sender.Setup(s => s.Send(new CancelOrderCommand("Z-0001", "+380501234567"),
            It.IsAny<CancellationToken>())).ReturnsAsync(outcome);

        var result = await sut.Cancel(
            "Z-0001", new CancelOrderRequest("+380501234567"), CancellationToken.None);

        StatusOf(result).Should().Be(status);
    }

    private static int? StatusOf(IActionResult result) => result switch
    {
        ObjectResult o => o.StatusCode,
        StatusCodeResult s => s.StatusCode,
        _ => null
    };
}
