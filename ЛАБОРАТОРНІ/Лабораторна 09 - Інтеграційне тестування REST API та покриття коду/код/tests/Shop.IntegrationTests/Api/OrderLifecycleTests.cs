using System.Net;
using System.Net.Http.Json;

namespace Shop.IntegrationTests.Api;

/// <summary>Історії цілком: від запиту HTTP до бази й назад.</summary>
public sealed class OrderLifecycleTests : IClassFixture<ShopApp>
{
    private readonly ShopApp app;
    private readonly HttpClient buyer;
    private readonly HttpClient bank;
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public OrderLifecycleTests(ShopApp app)
    {
        this.app = app;
        app.Reset();                                           // xUnit викликає конструктор перед кожним тестом
        buyer = app.CreateClient();
        bank = app.CreateBankClient();
    }

    [Fact]
    public async Task Order_FromCartToHands_PassesAllStates()
    {
        var created = await buyer.PostAsJsonAsync("/api/orders", Requests.Order(quantity: 2), Ct);
        created.StatusCode.Should().Be(HttpStatusCode.Created);
        var url = $"{created.Headers.Location}?phone={Requests.PhoneInUrl}";   // адресу дає сам сервер
        var number = (await created.JsonAsync()).Text("orderNumber")!;

        var placed = await (await buyer.GetAsync(url, Ct)).JsonAsync();
        placed.Text("state").Should().Be("Placed");
        placed.GetProperty("total").GetDecimal().Should().Be(241m);
        placed.Text("pickupCode").Should().BeNull();

        (await bank.PayAsync(number, 241m)).Should().Be("Accepted");
        var code = (await buyer.OrderAsync(number)).Text("pickupCode")!;
        app.Mail.Letters.Should().ContainSingle().Which.Text.Should().Contain(code);

        var cashier = await app.SignInAsync("cashier1");
        var ready = await cashier.PostAsync($"/api/store/orders/{number}/ready", null, Ct);
        ready.StatusCode.Should().Be(HttpStatusCode.NoContent);
        var issued = await cashier.PostAsJsonAsync($"/api/store/orders/{number}/issue", new { code }, Ct);
        issued.StatusCode.Should().Be(HttpStatusCode.NoContent);

        (await buyer.OrderAsync(number)).Text("state").Should().Be("Issued");
    }

    [Fact]
    public async Task Reserve_LastGoods_SecondBuyerGets409UntilFirstExpires()
    {
        var first = await buyer.PlaceAsync("TEA-02", quantity: 2);             // у магазині їх рівно 2
        var second = await buyer.PostAsJsonAsync("/api/orders", Requests.Order("TEA-02", 1), Ct);
        second.StatusCode.Should().Be(HttpStatusCode.Conflict);
        var shortage = (await second.JsonAsync()).GetProperty("shortages")[0];
        shortage.Text("sku").Should().Be("TEA-02");
        shortage.GetProperty("available").GetInt32().Should().Be(0);

        app.Clock.Advance(TimeSpan.FromMinutes(31));                          // прокидається фонове завдання
        await WaitForAsync(async () => (await buyer.OrderAsync(first)).Text("state") == "Cancelled");

        await buyer.PlaceAsync("TEA-02", quantity: 2);                         // товар повернувся на полицю
        app.Mail.Letters.Should().ContainSingle().Which.Text.Should().Contain(first);
    }

    [Fact]
    public async Task Payment_RepeatedByBank_IsDuplicateAndSendsOneLetter()
    {
        var number = await buyer.PlaceAsync();

        (await bank.PayAsync(number, 241m, "op-7")).Should().Be("Accepted");
        (await bank.PayAsync(number, 241m, "op-7")).Should().Be("Duplicate");

        app.Mail.Letters.Should().ContainSingle();
        app.Bank.Refunds.Should().BeEmpty();
    }

    [Fact]
    public async Task Payment_WrongAmount_IsRefundedAndOrderStaysPlaced()
    {
        var number = await buyer.PlaceAsync();

        (await bank.PayAsync(number, 240.99m, "op-8")).Should().Be("RefundNeeded");

        app.Bank.Refunds.Should().Equal(("op-8", 240.99m));
        (await buyer.OrderAsync(number)).Text("state").Should().Be("Placed");
    }

    /// <summary>Фонове завдання працює в іншому потоці, тож результату чекаємо, але не довше ніж 5 секунд.</summary>
    private static async Task WaitForAsync(Func<Task<bool>> condition)
    {
        for (var i = 0; i < 100; i++)
        {
            if (await condition())
                return;
            await Task.Delay(50, Ct);
        }
        Assert.Fail("Не дочекалися за 5 секунд");
    }
}
