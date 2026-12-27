using System.Net;

namespace Shop.IntegrationTests.Api;

/// <summary>Робоче місце касира. Перший тест закриває гілку, яку знайшов звіт про покриття.</summary>
public sealed class StoreOrdersTests : IClassFixture<ShopApp>
{
    private readonly ShopApp app;
    private readonly HttpClient buyer;
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public StoreOrdersTests(ShopApp app)
    {
        this.app = app;
        app.Reset();
        buyer = app.CreateClient();
    }

    [Fact]
    public async Task Ready_PressedTwice_SendsOneLetter()
    {
        var number = await buyer.PlaceAsync();
        await app.CreateBankClient().PayAsync(number, 241m);
        var cashier = await app.SignInAsync("cashier1");
        app.Mail.Reset();                                      // лист про оплату вже не цікавить

        var first = await cashier.PostAsync($"/api/store/orders/{number}/ready", null, Ct);
        var second = await cashier.PostAsync($"/api/store/orders/{number}/ready", null, Ct);

        first.StatusCode.Should().Be(HttpStatusCode.NoContent);
        second.StatusCode.Should().Be(HttpStatusCode.NoContent);
        app.Mail.Letters.Should().ContainSingle();             // покупця не турбуємо двічі
    }
}
