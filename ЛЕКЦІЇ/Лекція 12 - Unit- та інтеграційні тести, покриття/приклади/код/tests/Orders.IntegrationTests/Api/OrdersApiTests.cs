using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Orders.Bll;

namespace Orders.IntegrationTests.Api;

public class OrdersApiTests(OrdersApp app) : IClassFixture<OrdersApp>, IAsyncLifetime
{
    private readonly HttpClient http = app.CreateClient();
    private static CancellationToken Ct => TestContext.Current.CancellationToken;
    private static object Order(int quantity = 1, string sku = "TEA", string phone = "+380501234567") =>
        new { storeId = 1, phone, lines = new[] { new { sku, quantity } } };

    public async ValueTask InitializeAsync() => await app.ResetAsync();
    public ValueTask DisposeAsync() => ValueTask.CompletedTask;

    private async Task<string> Place(int quantity = 1)
    {
        var r = await http.PostAsJsonAsync("/orders", Order(quantity), Ct);
        return (await r.Content.ReadFromJsonAsync<PlaceResult>(Ct))!.Number!;
    }

    [Fact]
    public async Task FullCycle_CreateReadUpdateCancel()
    {
        var created = await http.PostAsJsonAsync("/orders", Order(2), Ct);
        Assert.Equal(HttpStatusCode.Created, created.StatusCode);
        var url = created.Headers.Location!;                                       // адресу дає сам сервер

        var view = await http.GetFromJsonAsync<OrderView>(url, Ct);
        Assert.Equal(("Placed", 400m, "***67"), (view!.State, view.Total, view.Phone));

        var put = await http.PutAsJsonAsync(url + "/phone", new { phone = "+380671112299" }, Ct);
        Assert.Equal(HttpStatusCode.NoContent, put.StatusCode);
        Assert.Equal("***99", (await http.GetFromJsonAsync<OrderView>(url, Ct))!.Phone);

        Assert.Equal(HttpStatusCode.NoContent, (await http.DeleteAsync(url, Ct)).StatusCode);
        Assert.Equal("Cancelled", (await http.GetFromJsonAsync<OrderView>(url, Ct))!.State);
        Assert.Equal(HttpStatusCode.Created, (await http.PostAsJsonAsync("/orders", Order(3), Ct)).StatusCode);   // товар повернувся
    }

    [Fact]
    public async Task Create_NotEnoughGoods_Conflict()
    {
        var r = await http.PostAsJsonAsync("/orders", Order(4), Ct);
        Assert.Equal(HttpStatusCode.Conflict, r.StatusCode);
        var body = await r.Content.ReadFromJsonAsync<PlaceResult>(Ct);
        Assert.Equal(new Shortage("TEA", 3), Assert.Single(body!.Shortages));
    }

    [Fact]
    public async Task Pay_ThenLateRepeat_IsDuplicate()
    {
        var number = await Place();
        var bankMessage = new { operationId = "op-1", amount = 200, approved = true };
        var first = await http.PostAsJsonAsync($"/orders/{number}/payments", bankMessage, Ct);
        var second = await http.PostAsJsonAsync($"/orders/{number}/payments", bankMessage, Ct);
        Assert.Equal("Accepted", await first.Content.ReadAsStringAsync(Ct));
        Assert.Equal("Duplicate", await second.Content.ReadAsStringAsync(Ct));
    }

    [Theory]
    [InlineData(null, HttpStatusCode.Unauthorized)]
    [InlineData("Buyer", HttpStatusCode.Forbidden)]
    [InlineData("Admin", HttpStatusCode.OK)]
    public async Task StoreList_DependsOnRole(string? role, HttpStatusCode expected)
    {
        var request = new HttpRequestMessage(HttpMethod.Get, "/orders?storeId=1");
        if (role is not null) request.Headers.Add("X-Test-Role", role);
        Assert.Equal(expected, (await http.SendAsync(request, Ct)).StatusCode);
    }

    [Fact]
    public async Task Errors_AreProblemDetails()
    {
        var paid = await Place();
        await http.PostAsJsonAsync($"/orders/{paid}/payments", new { operationId = "op-1", amount = 200, approved = true }, Ct);

        await AssertProblem(await http.PostAsJsonAsync("/orders", Order(phone: "123"), Ct), 400, "Хибні дані");
        await AssertProblem(await http.DeleteAsync("/orders/NOPE", Ct), 404, "Не знайдено");
        await AssertProblem(await http.DeleteAsync($"/orders/{paid}", Ct), 409, "Порушено правило");
        app.Bank.Down = true;
        await AssertProblem(await http.PostAsJsonAsync("/orders", Order(), Ct), 502, "Банк не відповідає");
        app.Bank.Down = false; app.Bank.Silent = true;                             // мовчить довше за HttpClient.Timeout
        await AssertProblem(await http.PostAsJsonAsync("/orders", Order(), Ct), 502, "Банк не відповідає");
    }

    [Fact]
    public async Task ChangePhone_BadModel_StoppedBeforeController()
    {
        var number = await Place();
        var r = await http.PutAsJsonAsync($"/orders/{number}/phone", new { phone = "123" }, Ct);
        Assert.Equal(HttpStatusCode.BadRequest, r.StatusCode);
    }

    private static async Task AssertProblem(HttpResponseMessage r, int status, string title)
    {
        Assert.Equal(status, (int)r.StatusCode);
        Assert.Equal("application/problem+json", r.Content.Headers.ContentType?.MediaType);
        var body = await r.Content.ReadFromJsonAsync<JsonElement>(Ct);
        Assert.Equal(title, body.GetProperty("title").GetString());
    }
}
