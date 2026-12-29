using Shop.UiTests.Pages;

namespace Shop.UiTests;

/// <summary>ВВ-1: каталог показує запаси вибраного магазину.</summary>
public class StoreTests(ShopServer server) : UiTest(server)
{
    [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
    public void Store_Changed_CatalogShowsItsStock(int _)
    {
        var catalog = CatalogPage.Open(Driver, Url);
        catalog.Availability("CUP-01").Should().Be("немає");

        catalog.ChooseStore("№ 2, вул. Руська");

        catalog.Availability("CUP-01").Should().Be("є");
    }
}
