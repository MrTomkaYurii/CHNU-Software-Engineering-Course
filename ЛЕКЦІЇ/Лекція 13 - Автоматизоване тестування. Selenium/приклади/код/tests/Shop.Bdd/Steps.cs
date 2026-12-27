using Microsoft.AspNetCore.Builder;
using OpenQA.Selenium.Chrome;
using Reqnroll;
using Shop.UiTests.Pages;
using Xunit;

namespace Shop.Bdd;

/// <summary>Кроки лише перекладають фразу на виклик сторінки. Локаторів тут немає.</summary>
[Binding]
public class Steps
{
    private const string Url = "http://127.0.0.1:5613";
    private static WebApplication app = null!;
    private static IWebDriver driver = null!;
    private CartPage cart = null!;
    private string name = "";

    [BeforeTestRun]
    public static async Task Start()
    {
        app = Site.Build(["--urls=" + Url, "--Logging:LogLevel:Default=Warning"]);
        await app.StartAsync();
        var options = new ChromeOptions();
        options.AddArgument("--headless=new");
        driver = new ChromeDriver(options);
    }

    [AfterTestRun]
    public static async Task Stop() { driver.Quit(); await app.DisposeAsync(); }

    [AfterScenario]
    public void Forget() => driver.Manage().Cookies.DeleteAllCookies();

    [Given("у кошику є {string}")]
    public void InCart(string product)
    {
        name = product;
        var page = CatalogPage.Open(driver, Url);
        page.Add(product == "Чай" ? "TEA" : "SET").Header.WaitForCartCount(1);
        cart = page.Header.OpenCart();
    }

    [When("покупець змінює кількість на {int}")]
    public void Change(int quantity) => cart.SetQuantity(name, quantity);

    [Then("до сплати {decimal} грн")]
    public void Total(decimal expected) => Assert.Equal(expected, cart.Total);
}
