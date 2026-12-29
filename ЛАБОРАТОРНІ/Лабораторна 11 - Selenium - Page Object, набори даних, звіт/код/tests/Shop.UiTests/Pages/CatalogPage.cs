namespace Shop.UiTests.Pages;

/// <summary>Дані покупця. Типові правильні: тест змінює лише те, що перевіряє.</summary>
public sealed record Buyer(
    string Name = "Олена",
    string Phone = "+380501234567",
    string Email = "olena@example.com");

/// <summary>Сторінка «/»: каталог, кошик, оформлення (ВВ-1, ВВ-2).</summary>
public sealed class CatalogPage : PageBase
{
    private static readonly By AnyProduct = By.CssSelector("[data-testid^='product-']");

    private CatalogPage(IWebDriver driver) : base(driver) { }

    public string Total => Read("total");
    public string Message => Read("error");
    public string TypedName => Driver.FindElement(Test("name")).GetDomProperty("value")!;

    public static CatalogPage Open(IWebDriver driver, string url)
    {
        Journal.Write("Відкрити каталог");
        driver.Navigate().GoToUrl(url);
        var page = new CatalogPage(driver);
        page.Visible(AnyProduct);                              // товари вже прийшли
        return page;
    }

    public string Availability(string sku) =>
        Driver.FindElement(By.XPath($"//tr[@data-testid='product-{sku}']/td[3]")).Text;

    public CatalogPage ChooseStore(string name)
    {
        Journal.Write($"Вибрати магазин «{name}»");
        var old = Visible(AnyProduct);                  // рядок попереднього магазину
        new SelectElement(Driver.FindElement(Test("store"))).SelectByText(name);
        Wait(_ => IsGone(old), $"каталог магазину «{name}»");
        return this;
    }

    public CatalogPage Add(string sku, int times = 1)
    {
        Journal.Write($"Покласти в кошик {sku}, разів: {times}");
        for (var i = 0; i < times; i++)
            Visible(Test("add-" + sku)).Click();
        return this;
    }

    public CartRow Cart(string sku) => new(Driver, sku);

    /// <summary>Замовлення прийняли: покупець уже на його сторінці.</summary>
    public OrderPage PlaceOrder(Buyer buyer)
    {
        Submit(buyer);
        Wait(d => IsOrder(d.Url) || Message != "", "відповідь на замовлення");
        if (!IsOrder(Driver.Url))
            throw new InvalidOperationException("Замовлення не прийняли: " + Message);
        return OrderPage.Arrived(Driver);
    }

    /// <summary>У замовленні відмовили: покупець лишився тут і бачить пояснення.</summary>
    public CatalogPage PlaceRefusedOrder(Buyer buyer)
    {
        Submit(buyer);
        Wait(_ => Message != "", "пояснення відмови");
        return this;
    }

    private static bool IsOrder(string url) => url.Contains("/order.html");

    private void Submit(Buyer buyer)
    {
        Journal.Write($"Оформити: {buyer}");
        Fill("name", buyer.Name);
        Fill("phone", buyer.Phone);
        Fill("email", buyer.Email);
        Visible(Test("place-order")).Click();
    }
}
