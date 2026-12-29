using Shop.UiTests.Pages;

namespace Shop.UiTests;

/// <summary>ВВ-1: кошик рахує суму на сторінці, ще до сервера.</summary>
public class CartTests(ShopServer server) : UiTest(server)
{
    [Theory]
    [InlineData("CHO-01", 4, "301,00 грн")]
    [InlineData("HON-01", 3, "737,70 грн")]
    [InlineData("COF-01", 10, "3100,00 грн")]
    public void Quantity_Changed_TotalIsRecounted(string sku, int quantity, string total)
    {
        var catalog = CatalogPage.Open(Driver, Url).Add(sku);

        catalog.Cart(sku).SetQuantity(quantity);

        catalog.Total.Should().Be(total);
    }

    [Fact]
    public void Row_Removed_OtherGoodsStay()
    {
        var catalog = CatalogPage.Open(Driver, Url).Add("TEA-01").Add("CHO-01");

        catalog.Cart("TEA-01").Remove();

        catalog.Cart("CHO-01").Quantity.Should().Be(1);
        catalog.Total.Should().Be("75,25 грн");
    }
}
