using Microsoft.Extensions.Time.Testing;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Application.Orders;
using Shop.Domain.Catalog;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Tests;

namespace Shop.Application.Tests;

public class PlaceOrderHandlerTests
{
    private readonly Mock<IProductRepository> products = new();
    private readonly Mock<IOrderRepository> orders = new();
    private readonly Mock<IStock> stock = new();
    private readonly Mock<IUnitOfWork> unitOfWork = new();
    private readonly Mock<IPaymentGateway> bank = new();
    private readonly FakeTimeProvider clock = new(Make.Noon);
    private readonly PlaceOrderHandler sut;                    // system under test

    public PlaceOrderHandlerTests()
    {
        // Звичайний хід: товар є, залишку вистачає, банк відповідає.
        products.Setup(p => p.FindAsync("TEA-01", It.IsAny<CancellationToken>()))
            .ReturnsAsync(new Product("TEA-01", "Чай карпатський", new Money(120.50m)));
        orders.Setup(o => o.NextNumberAsync(It.IsAny<CancellationToken>()))
            .ReturnsAsync("Z-0007");
        StockAnswers();
        bank.Setup(b => b.StartAsync(
                "Z-0007", new Money(241), It.IsAny<CancellationToken>()))
            .ReturnsAsync("/bank");

        sut = new PlaceOrderHandler(products.Object, orders.Object, stock.Object,
            unitOfWork.Object, bank.Object, clock);
    }

    [Fact]
    public async Task Handle_EverythingAvailable_SavesOrderWithFixedPrice()
    {
        // Arrange
        Order? saved = null;
        orders.Setup(o => o.Add(It.IsAny<Order>())).Callback<Order>(o => saved = o);

        // Act
        var result = await sut.Handle(Command(), CancellationToken.None);

        // Assert
        result.Should().BeEquivalentTo(
            new PlaceOrderResult("Z-0007", "/bank", []));
        saved!.Total().Should().Be(new Money(241.00m));
        saved.ReservedUntil.Should().Be(Make.Noon.AddMinutes(30));
        unitOfWork.Verify(
            u => u.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task Handle_NotEnoughStock_ReturnsShortageAndSavesNothing()
    {
        StockAnswers(new Shortage("TEA-01", Available: 1));

        var result = await sut.Handle(Command(), CancellationToken.None);

        result.OrderNumber.Should().BeNull();
        result.Shortages.Should().Equal(new Shortage("TEA-01", 1));
        orders.Verify(o => o.Add(It.IsAny<Order>()), Times.Never);
        unitOfWork.Verify(
            u => u.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Never);
        bank.VerifyNoOtherCalls();
    }

    [Fact]
    public async Task Handle_BankIsSilent_KeepsOrderWithoutPaymentPage()
    {
        bank.Setup(b => b.StartAsync(
                It.IsAny<string>(), It.IsAny<Money>(), It.IsAny<CancellationToken>()))
            .ThrowsAsync(new TimeoutException());

        var result = await sut.Handle(Command(), CancellationToken.None);

        result.OrderNumber.Should().Be("Z-0007");
        result.PaymentPage.Should().BeNull();
        unitOfWork.Verify(
            u => u.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task Handle_UnknownSku_ThrowsNotFound()
    {
        var act = () => sut.Handle(Command("NO-SUCH"), CancellationToken.None);

        await act.Should().ThrowAsync<NotFoundException>().WithMessage("*NO-SUCH*");
        orders.Verify(o => o.Add(It.IsAny<Order>()), Times.Never);
    }

    private static PlaceOrderCommand Command(string sku = "TEA-01") =>
        new(1, "Олена", "+380501234567", "olena@example.com", [new CartLine(sku, 2)]);

    private void StockAnswers(params Shortage[] shortages) =>
        stock.Setup(s => s.TryReserveAsync(It.IsAny<string>(), 1,
                It.IsAny<IReadOnlyList<OrderItem>>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(shortages);
}
