using System.Net;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;

namespace Shop.IntegrationTests.Api;

/// <summary>Відмова має правильний код, сталу форму і не розповідає зайвого.</summary>
public sealed class ErrorTests : IClassFixture<ShopApp>
{
    private readonly ShopApp app;
    private readonly HttpClient http;
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public ErrorTests(ShopApp app)
    {
        this.app = app;
        app.Reset();
        http = app.CreateClient();
    }

    [Fact]
    public async Task Place_BadPhoneAndQuantity_Returns400NamingFields()
    {
        var bad = Requests.Order(quantity: 0, phone: "0501234567");

        var answer = await http.PostAsJsonAsync("/api/orders", bad, Ct);

        var problem = await ProblemAsync(answer, 400, "Запит містить помилки");
        var errors = problem.GetProperty("errors");
        errors.GetProperty("Phone")[0].GetString().Should().Contain("+380");
        errors.EnumerateObject().Select(e => e.Name)
            .Should().BeEquivalentTo("Phone", "Lines[0].Quantity");
    }

    [Fact]
    public async Task Place_BrokenJson_Returns400()
    {
        var body = new StringContent("{ \"storeId\": ", Encoding.UTF8, "application/json");

        var answer = await http.PostAsync("/api/orders", body, Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.BadRequest);
    }

    [Fact]
    public async Task Place_UnknownProduct_Returns404()
    {
        var order = Requests.Order(sku: "NOPE");

        var answer = await http.PostAsJsonAsync("/api/orders", order, Ct);

        var problem = await ProblemAsync(answer, 404, "Не знайдено");
        problem.Text("detail").Should().Contain("NOPE");
    }

    [Fact]
    public async Task Get_ForeignAndMissingOrder_LookTheSame()
    {
        var number = await http.PlaceAsync();

        var foreign = await GetAsync(number, "%2B380671112233");
        var missing = await GetAsync("Z-9999", Requests.PhoneInUrl);

        var first = await ProblemAsync(foreign, 404, "Не знайдено");
        var second = await ProblemAsync(missing, 404, "Не знайдено");
        first.Text("detail").Should().Be($"Замовлення «{number}» не знайдено");
        second.Text("detail").Should().Be("Замовлення «Z-9999» не знайдено");
    }

    [Fact]
    public async Task Ready_UnpaidOrder_Returns409()
    {
        var number = await http.PlaceAsync();
        var cashier = await app.SignInAsync("cashier1");

        var answer = await cashier.PostAsync($"/api/store/orders/{number}/ready", null, Ct);

        await ProblemAsync(answer, 409, "Правило порушено");
    }

    [Fact]
    public async Task Place_BankSilent_KeepsOrderWithoutPaymentPage()
    {
        app.Bank.Failure = new TimeoutException();

        var answer = await http.PostAsJsonAsync("/api/orders", Requests.Order(), Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.Created);
        (await answer.JsonAsync()).Text("paymentPage").Should().BeNull();
    }

    [Fact]
    public async Task Place_UnexpectedFailure_Returns500WithoutDetails()
    {
        app.Bank.Failure = new InvalidOperationException("пароль до банку: qwerty");

        var answer = await http.PostAsJsonAsync("/api/orders", Requests.Order(), Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.InternalServerError);
        var text = await answer.Content.ReadAsStringAsync(Ct);
        text.Should().NotContain("qwerty").And.NotContain("Exception");
    }

    private Task<HttpResponseMessage> GetAsync(string number, string phone) =>
        http.GetAsync($"/api/orders/{number}?phone={phone}", Ct);

    private static async Task<JsonElement> ProblemAsync(
        HttpResponseMessage answer, int status, string title)
    {
        ((int)answer.StatusCode).Should().Be(status);
        var type = answer.Content.Headers.ContentType?.MediaType;
        type.Should().Be("application/problem+json");
        var problem = await answer.JsonAsync();
        problem.GetProperty("status").GetInt32().Should().Be(status);
        problem.Text("title").Should().Be(title);
        return problem;
    }
}
