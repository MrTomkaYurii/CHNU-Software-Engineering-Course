using OpenQA.Selenium.Support.UI;

namespace Shop.UiTests.Pages;

/// <summary>Спільне для всіх сторінок: пошук за data-testid і явне очікування.</summary>
public abstract class PageBase(IWebDriver driver)
{
    protected readonly IWebDriver Driver = driver;
    protected static By Test(string id) => By.CssSelector($"[data-testid='{id}']");

    protected T Wait<T>(Func<IWebDriver, T> condition, string what, int seconds = 5)
    {
        var wait = new WebDriverWait(Driver, TimeSpan.FromSeconds(seconds)) { Message = "Не дочекалися: " + what };
        wait.IgnoreExceptionTypes(typeof(StaleElementReferenceException));         // таблицю перемалювали, поки умова її читала
        return wait.Until(condition);
    }

    protected IWebElement Visible(By by) => Wait(d => d.FindElements(by).FirstOrDefault(e => e.Displayed), by.ToString())!;

    protected static bool IsStale(IWebElement e)
    {
        try { _ = e.Enabled; return false; } catch (StaleElementReferenceException) { return true; }
    }

    public Header Header => new(Driver);
}

/// <summary>Рядок кошика. Пам'ятає назву товару, а не елемент, тому переживає перемальовування.</summary>
public class CartRow(IWebDriver driver, string name) : PageBase(driver)
{
    private IWebElement Root => Visible(By.XPath($"//tbody/tr[td[1]='{name}']"));
    public decimal Price => decimal.Parse(Root.FindElement(By.XPath("./td[2]")).Text);
    public void Remove()
    {
        var row = Root;
        row.FindElement(By.TagName("button")).Click();
        Wait(_ => IsStale(row), $"зникнення рядка «{name}»");
    }
}

/// <summary>Компонент: шапка однакова на всіх сторінках, тому описана один раз.</summary>
public class Header(IWebDriver driver) : PageBase(driver)
{
    public int CartCount => int.Parse(Driver.FindElement(Test("cart-count")).Text);
    public string User => Visible(Test("user")).Text;
    public void WaitForCartCount(int expected) => Wait(_ => CartCount == expected, $"лічильник кошика {expected}");
    public CartPage OpenCart() { Visible(Test("cart-link")).Click(); return new CartPage(Driver); }

    public CatalogPage OpenCategory(string name)
    {
        new OpenQA.Selenium.Interactions.Actions(Driver).MoveToElement(Driver.FindElement(Test("menu"))).Perform();
        Visible(By.XPath($"//li[text()='{name}']")).Click();
        return new CatalogPage(Driver);
    }
}

public class CatalogPage(IWebDriver driver) : PageBase(driver)
{
    private static readonly By Cards = By.CssSelector("[data-testid^='product-']");

    public static CatalogPage Open(IWebDriver driver, string url, string query = "")
    {
        driver.Navigate().GoToUrl(url + "/" + query);
        return new CatalogPage(driver);
    }

    public IReadOnlyList<string> Names
    {
        get
        {
            // Сама лише відсутність напису «Завантаження» нічого не доводить: на попередній сторінці його теж немає
            Wait(d => d.FindElements(By.CssSelector(".grid")).Count == 1 && d.FindElements(Test("spinner")).Count == 0, "список товарів");
            return [.. Driver.FindElements(Cards).Select(c => c.FindElement(By.TagName("h3")).Text)];
        }
    }

    public CatalogPage Add(string sku) { Visible(Test("add-" + sku)).Click(); return this; }

    public CatalogPage Search(string text)
    {
        var box = Visible(By.Id("search"));
        box.Clear();
        box.SendKeys(text);
        return this;
    }
}

public class CartPage(IWebDriver driver) : PageBase(driver)
{
    public static CartPage Open(IWebDriver driver, string url) { driver.Navigate().GoToUrl(url + "/cart"); return new CartPage(driver); }

    private static By RowOf(string name) => By.XPath($"//tbody/tr[td[1]='{name}']");
    public CartRow Row(string name) => new(Driver, name);
    public decimal Total => decimal.Parse(Visible(Test("total")).Text, System.Globalization.CultureInfo.InvariantCulture);
    public string Message => Wait(d => d.FindElement(Test("message")).Text is { Length: > 0 } t ? t : null, "повідомлення")!;

    public CartPage SetQuantity(string name, int quantity)
    {
        var before = Visible(RowOf(name));
        var input = before.FindElement(By.TagName("input"));
        input.SendKeys(Keys.Control + "a");
        input.SendKeys(quantity.ToString() + Keys.Tab);
        Wait(_ => IsStale(before), "перемальовану таблицю");               // рядок замінено новим
        return this;
    }

    public CartPage FillOrder(string phone, string store, bool card = false)
    {
        Visible(By.Id("phone")).SendKeys(phone);
        if (store != "") new SelectElement(Driver.FindElement(By.Id("store"))).SelectByText(store);
        if (card) Driver.FindElement(By.CssSelector("[name=payment][value=card]")).Click();
        return this;
    }

    public CartPage Submit() { Visible(Test("place")).Click(); return this; }

    public CartPage PayInBank(string code)
    {
        Wait(d => { try { return d.SwitchTo().Frame("bank"); } catch (NoSuchFrameException) { return null; } }, "вікно банку");
        Visible(By.Id("code")).SendKeys(code);
        Driver.FindElement(By.Id("pay")).Click();
        Driver.SwitchTo().DefaultContent();
        return this;
    }

    public CartPage WaitForMessage(string part) { Wait(_ => Message.Contains(part), $"повідомлення «{part}»"); return this; }
}

public class LoginPage(IWebDriver driver) : PageBase(driver)
{
    public static LoginPage Open(IWebDriver driver, string url) { driver.Navigate().GoToUrl(url + "/login"); return new LoginPage(driver); }
    public string Error => Wait(d => d.FindElement(By.CssSelector("[role=alert]")).Text is { Length: > 0 } t ? t : null, "повідомлення про помилку")!;

    public CatalogPage SignIn(string email, string password)
    {
        Visible(By.Id("email")).SendKeys(email);
        Driver.FindElement(By.Id("password")).SendKeys(password);
        Driver.FindElement(By.CssSelector("button[type=submit]")).Click();
        return new CatalogPage(Driver);
    }
}

public class OrdersPage(IWebDriver driver) : PageBase(driver)
{
    public static OrdersPage Open(IWebDriver driver, string url) { driver.Navigate().GoToUrl(url + "/orders"); return new OrdersPage(driver); }

    /// <summary>Клітинку шукаємо за змістом рядка й назвою стовпця, а не за номером.</summary>
    public string Cell(string number, string column)
    {
        var row = Visible(By.XPath($"//tbody/tr[td='{number}']"));
        var headers = Driver.FindElements(By.CssSelector("#orders th")).Select(h => h.Text).ToList();
        return row.FindElements(By.TagName("td"))[headers.IndexOf(column)].Text;
    }

    public IAlert AskToCancel(string number)
    {
        Visible(By.XPath($"//tbody/tr[td='{number}']//button")).Click();
        return Wait(d => { try { return d.SwitchTo().Alert(); } catch (NoAlertPresentException) { return null; } }, "запитання")!;
    }

    public OrdersPage WaitForState(string number, string state)
    {
        Wait(_ => { try { return Cell(number, "Стан") == state; } catch (StaleElementReferenceException) { return false; } }, $"стан «{state}»");
        return this;
    }
}
