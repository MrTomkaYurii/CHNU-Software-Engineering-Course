using System.Net;
using System.Net.Http.Json;

namespace Shop.IntegrationTests.Api;

/// <summary>Хто що може. 401: система не знає, хто ви. 403: знає, але не можна.</summary>
public sealed class AccessTests : IClassFixture<ShopApp>
{
    private readonly ShopApp app;
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public AccessTests(ShopApp app)
    {
        this.app = app;
        app.Reset();
    }

    [Theory]
    [InlineData(null, HttpStatusCode.Unauthorized)]
    [InlineData("manager1", HttpStatusCode.Forbidden)]
    [InlineData("cashier1", HttpStatusCode.OK)]
    public async Task StoreOrders_DependOnRole(string? login, HttpStatusCode expected)
    {
        var http = login is null ? app.CreateClient() : await app.SignInAsync(login);

        var answer = await http.GetAsync("/api/store/orders", Ct);

        answer.StatusCode.Should().Be(expected);
    }

    [Fact]
    public async Task StoreOrders_ForgedToken_Returns401()
    {
        var http = await app.SignInAsync("cashier1");
        var token = http.DefaultRequestHeaders.Authorization!.Parameter!;
        var forged = token[..^4] + "AAAA";   // зіпсовано підпис
        http.DefaultRequestHeaders.Authorization = new("Bearer", forged);

        var answer = await http.GetAsync("/api/store/orders", Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.Unauthorized);
    }

    [Fact]
    public async Task StoreOrders_CashierSeesOnlyOwnStore()
    {
        var buyer = app.CreateClient();
        var bank = app.CreateBankClient();
        var mine = await buyer.PlaceAsync(storeId: 1);
        var other = await buyer.PlaceAsync(storeId: 2);
        await bank.PayAsync(mine, 241m, "op-1");
        await bank.PayAsync(other, 241m, "op-2");

        var cashier = await app.SignInAsync("cashier1");
        var list = await (await cashier.GetAsync("/api/store/orders", Ct)).JsonAsync();

        list.EnumerateArray().Select(o => o.Text("number")).Should().Equal(mine);
        var foreign = await cashier.PostAsync($"/api/store/orders/{other}/ready", null, Ct);
        foreign.StatusCode.Should().Be(HttpStatusCode.NotFound);
    }

    [Theory]
    [InlineData(null)]
    [InlineData("чужий-ключ")]
    public async Task Payment_WithoutBankKey_Returns401AndChangesNothing(string? key)
    {
        var http = app.CreateClient();
        var number = await http.PlaceAsync();
        if (key is not null)
            http.DefaultRequestHeaders.TryAddWithoutValidation("X-Bank-Key", key);

        var message = new
        {
            orderNumber = number, operationId = "op-1", amount = 241, approved = true
        };
        var answer = await http.PostAsJsonAsync("/api/payments", message, Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.Unauthorized);
        (await http.OrderAsync(number)).Text("state").Should().Be("Placed");
    }
}
