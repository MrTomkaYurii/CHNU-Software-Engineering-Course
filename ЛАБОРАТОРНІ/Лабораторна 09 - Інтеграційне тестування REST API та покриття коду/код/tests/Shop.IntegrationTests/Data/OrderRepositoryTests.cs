using Microsoft.EntityFrameworkCore;
using Shop.Application.Common;
using Shop.Application.Abstractions;
using Shop.Domain.Common;
using Shop.Domain.Orders;
using Shop.Infrastructure.Persistence;

namespace Shop.IntegrationTests.Data;

/// <summary>Сховище замовлень на справжньому SQL. Пишемо одним контекстом, читаємо іншим.</summary>
public sealed class OrderRepositoryTests : IDisposable
{
    private readonly SqliteDatabase database = new();          // нова база для кожного тесту
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public void Dispose() => database.Dispose();

    private async Task SaveAsync(params Order[] orders)
    {
        await using var db = database.NewContext();
        db.Orders.AddRange(orders);
        await db.SaveChangesAsync(Ct);
    }

    [Fact]
    public async Task Add_ThenFindInNewContext_ReturnsWholeOrder()
    {
        await SaveAsync(Sample.Paid("Z-0001", "7315"));

        await using var db = database.NewContext();            // інший контекст: читаємо базу, а не пам'ять
        var order = await new OrderRepository(db).FindAsync("Z-0001", Ct);

        order.Should().NotBeNull();
        order!.State.Should().Be(OrderState.Paid);
        order.Total().Should().Be(new Money(551m));
        order.Items.Should().HaveCount(2);
        order.Payments.Should().ContainSingle().Which.OperationId.Should().Be("op-Z-0001");
        order.PickupCode.Should().Be(new PickupCode("7315"));
        order.Recipient.Phone.Should().Be(PhoneNumber.Parse("+380501234567"));
        order.ReservedUntil.Should().Be(Sample.Noon.AddMinutes(30));
    }

    [Fact]
    public async Task NextNumber_CalledTwice_GivesDifferentNumbers()
    {
        await using var db = database.NewContext();
        var sut = new OrderRepository(db);

        var first = await sut.NextNumberAsync(Ct);
        var second = await sut.NextNumberAsync(Ct);

        first.Should().Be("Z-0001");
        second.Should().Be("Z-0002");
    }

    [Theory]
    [InlineData(-1, false)]                                    // за мілісекунду до строку
    [InlineData(0, true)]                                      // рівно в строк
    public async Task Expired_AroundDeadline_FollowsBorder(int milliseconds, bool found)
    {
        await SaveAsync(Sample.Order("Z-0001"), Sample.Paid("Z-0002", "1111"));                  // оплаченого немає ніколи

        await using var db = database.NewContext();
        var expired = await new OrderRepository(db).ExpiredAsync(
            Sample.Noon.AddMinutes(30).AddMilliseconds(milliseconds), Ct);

        expired.Should().Equal(found ? ["Z-0001"] : []);
    }

    [Fact]
    public async Task ActiveInStore_MixedOrders_TakesOnlyPaidAndReadyOfThisStore()
    {
        var ready = Sample.Paid("Z-0003", "3333");
        ready.MarkReady();
        var issued = Sample.Paid("Z-0004", "4444");
        issued.MarkReady();
        issued.Issue(1, "4444", Sample.Noon);
        await SaveAsync(ready, issued, Sample.Order("Z-0001"), Sample.Paid("Z-0002", "2222"),
            Sample.Paid("Z-0005", "5555", storeId: 2));

        await using var db = database.NewContext();
        var active = await new OrderRepository(db).ActiveInStoreAsync(1, Ct);

        active.Select(o => o.Number).Should().Equal("Z-0002", "Z-0003");
    }

    [Fact]
    public async Task Save_TwoSessionsChangeOneOrder_SecondGetsConcurrencyException()
    {
        await SaveAsync(Sample.Order("Z-0001"));
        await using var cancelling = database.NewContext();
        await using var paying = database.NewContext();
        var first = await cancelling.Orders.SingleAsync(Ct);
        var second = await paying.Orders.SingleAsync(Ct);      // обидва бачать «оформлене»

        first.Cancel();
        await ((IUnitOfWork)cancelling).SaveChangesAsync(Ct);
        second.RegisterPayment(new Payment("op-1", second.Total(), true));
        var act = () => ((IUnitOfWork)paying).SaveChangesAsync(Ct);

        await act.Should().ThrowAsync<ConcurrencyException>();
        await using var db = database.NewContext();
        (await db.Orders.SingleAsync(Ct)).State.Should().Be(OrderState.Cancelled);
    }
}
