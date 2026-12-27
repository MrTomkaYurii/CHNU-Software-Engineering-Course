using System.Net;
using System.Net.Http.Json;
using System.Text.Json;

namespace Shop.IntegrationTests.Api;

/// <summary>Чи застосунок узагалі зібрано: служби знайдено, база відповідає, адреси існують.</summary>
public sealed class StartupTests(ShopApp app) : IClassFixture<ShopApp>
{
    private readonly HttpClient http = app.CreateClient();
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    [Theory]
    [InlineData("/health/live")]
    [InlineData("/health/ready")]
    [InlineData("/openapi/v1.json")]
    [InlineData("/")]
    public async Task Get_ServicePage_Returns200(string url)
    {
        var answer = await http.GetAsync(url, Ct);

        answer.StatusCode.Should().Be(HttpStatusCode.OK);
    }

    [Fact]
    public async Task Catalog_SeededStore_ReturnsGoodsWithPriceAndAvailability()
    {
        var goods = await http.GetFromJsonAsync<JsonElement>("/api/catalog?storeId=1", Ct);

        goods.GetArrayLength().Should().Be(6);
        var tea = goods.EnumerateArray().Single(g => g.GetProperty("sku").GetString() == "TEA-01");
        tea.GetProperty("price").GetDecimal().Should().Be(120.50m);
        tea.GetProperty("availability").GetString().Should().Be("Available");
    }
}
