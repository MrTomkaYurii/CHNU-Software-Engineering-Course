using System.Text.Json;
using Shop.UiTests.Pages;

namespace Shop.UiTests;

/// <summary>ВВ-2, відмови: кожне пояснення сервера доходить до екрана.</summary>
public class RefusalTests(ShopServer server) : UiTest(server)
{
    public sealed record Refusal(Buyer Buyer, string Sku, int Times, string Message);

    private static readonly Dictionary<string, Refusal> Cases = Load();

    public static IEnumerable<TheoryDataRow<string>> Names =>
        Cases.Keys.Select(name => new TheoryDataRow<string>(name));

    [Theory, MemberData(nameof(Names))]
    public void Order_Refused_ExplanationIsShown(string refusal)
    {
        var (buyer, sku, times, message) = Cases[refusal];
        var catalog = CatalogPage.Open(Driver, Url).Add(sku, times);

        catalog.PlaceRefusedOrder(buyer);

        catalog.Message.Should().Be(message);
        catalog.Cart(sku).Exists.Should().Be(times > 0);                // кошик не зник
        catalog.TypedName.Should().Be(buyer.Name);                      // і введене теж
    }

    private static Dictionary<string, Refusal> Load()
    {
        var file = Path.Combine(AppContext.BaseDirectory, "Data", "refusals.json");
        return JsonSerializer.Deserialize<Dictionary<string, Refusal>>(
            File.ReadAllText(file), JsonSerializerOptions.Web)!;
    }
}
