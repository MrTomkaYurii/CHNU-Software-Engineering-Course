namespace Shop.UiTests.Practice;

public class FirstTest(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Catalog_Opened_HasHeading()
    {
        Driver.Navigate().GoToUrl(Url);                                  // відкрити

        var heading = Driver.FindElement(By.TagName("h1"));              // знайти

        heading.Text.Should().Be("Каталог");                             // перевірити
        Driver.Title.Should().Be("Каталог · Система замовлень");
    }

    [Fact]
    public void Tea_AddedToCart_TotalShown()
    {
        Driver.Navigate().GoToUrl(Url);

        Visible(Test("add-TEA-01")).Click();

        Driver.FindElement(Test("total")).Text.Should().Be("120,50 грн");
    }
}
