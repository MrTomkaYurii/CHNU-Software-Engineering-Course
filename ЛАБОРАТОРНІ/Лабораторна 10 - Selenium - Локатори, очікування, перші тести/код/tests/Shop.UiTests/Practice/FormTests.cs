namespace Shop.UiTests.Practice;

/// <summary>Крок 7. Поля, списки, таблиця: по одному прийому на тест.</summary>
public class FormTests : UiTest
{
    public FormTests(ShopServer server) : base(server) => Driver.Navigate().GoToUrl(Url);

    [Fact]
    public void Phone_Typed_IsInPropertyNotInAttribute()
    {
        var phone = Driver.FindElement(Test("phone"));

        phone.SendKeys("+380501234567");

        phone.Text.Should().BeEmpty();                                   // текст поля завжди порожній
        phone.GetDomAttribute("value").Should().BeNull();                // у розмітці нічого не змінилося
        phone.GetDomProperty("value").Should().Be("+380501234567");      // а ось те, що бачить людина
    }

    [Fact]
    public void Store_Changed_CatalogShowsItsStock()
    {
        Visible(Test("product-CUP-01"));
        Cell("CUP-01", "Наявність").Should().Be("немає");

        new SelectElement(Driver.FindElement(Test("store"))).SelectByText("№ 2, вул. Руська");

        Wait(_ => Cell("CUP-01", "Наявність") == "є", "горнятка магазину № 2");
        Driver.FindElement(Test("add-CUP-01")).Enabled.Should().BeTrue();
        Driver.FindElement(Test("add-TEA-02")).Enabled.Should().BeFalse();
    }

    [Fact]
    public void Quantity_Replaced_TotalIsRecounted()
    {
        Visible(Test("add-CHO-01")).Click();

        var quantity = Driver.FindElement(Test("quantity-CHO-01"));
        quantity.SendKeys(Keys.Control + "a");                           // виділити все
        quantity.SendKeys("4" + Keys.Tab);                               // надрукувати поверх і вийти з поля

        Driver.FindElement(Test("total")).Text.Should().Be("301,00 грн");
    }

    [Fact]
    public void Quantity_Cleared_FieldIsReplacedByNewOne()
    {
        Visible(Test("add-CHO-01")).Click();
        var quantity = Driver.FindElement(Test("quantity-CHO-01"));

        quantity.Clear();                                                // сторінка перемалювала кошик

        var typing = () => quantity.SendKeys("4");
        typing.Should().Throw<StaleElementReferenceException>();         // а це поле вже не на сторінці
    }

    [Fact]
    public void Checkout_KeyboardOnly_ReachesTheButton()
    {
        Visible(Test("add-CHO-01")).Click();

        Driver.FindElement(Test("name")).SendKeys("Олена" + Keys.Tab);
        Driver.SwitchTo().ActiveElement().SendKeys("+380501234567" + Keys.Tab);
        Driver.SwitchTo().ActiveElement().SendKeys("olena@example.com" + Keys.Tab);
        Driver.SwitchTo().ActiveElement().SendKeys(Keys.Enter);

        WaitForText(Test("order-state"), "Оформлене");
    }

    private string Cell(string sku, string column)
    {
        var headers = Driver.FindElements(By.CssSelector("table:has([data-testid=catalog]) th"));
        var index = headers.Select(h => h.Text).ToList().IndexOf(column);
        var row = Driver.FindElement(Test("product-" + sku));
        return row.FindElements(By.TagName("td"))[index].Text;
    }
}
