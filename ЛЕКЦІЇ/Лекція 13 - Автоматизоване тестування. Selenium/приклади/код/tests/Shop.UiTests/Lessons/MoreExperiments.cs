using System.Diagnostics;
using Deque.AxeCore.Selenium;
using OpenQA.Selenium.Support.UI;
using Shop.UiTests.Pages;

namespace Shop.UiTests.Lessons;

[Trait("Навіщо", "Дослід")]
public class MoreExperiments(ShopServer server) : UiTest(server)
{
    private static void Print(string line) => TestContext.Current.TestOutputHelper!.WriteLine(line);

    /// <summary>Та сама помилка, що була в нашому CatalogPage: умова справджується ще на попередній сторінці.</summary>
    [Fact]
    public void WrongCondition_ReadsPreviousPage()
    {
        int empty = 0;
        for (int i = 0; i < 20; i++)
        {
            LoginPage.Open(Driver, Url).SignIn("olena@example.com", "correct-horse");
            new WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.FindElements(By.CssSelector("[data-testid=spinner]")).Count == 0);
            if (Driver.FindElements(By.CssSelector("[data-testid^=product-]")).Count == 0) empty++;
            new WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.FindElements(By.CssSelector(".grid")).Count == 1);   // дати переходу завершитися
        }
        Print($"Хибна умова: порожній список у {empty} випадках із 20");
        Assert.InRange(empty, 0, 19);   // скільки саме, залежить від швидкості комп'ютера: це і є нестабільність
    }

    /// <summary>Скільки коштує підготувати одне замовлення через сторінки й через API.</summary>
    [Fact]
    public async Task Prepare_ThroughPagesAndApi()
    {
        var clock = Stopwatch.StartNew();
        for (int i = 0; i < 5; i++)
        {
            CatalogPage.Open(Driver, Url).Add("TEA").Header.WaitForCartCount(1);
            CartPage.Open(Driver, Url).FillOrder("+380501234567", "Чернівці, Руська 12").Submit().WaitForMessage("прийнято");
        }
        var pages = clock.ElapsedMilliseconds / 5;
        clock.Restart();
        for (int i = 0; i < 5; i++) { await Api.PutInCart("TEA", 1); await Api.PlaceOrder(); }
        Print($"Одне замовлення: сторінки {pages} мс, API {clock.Elapsed.TotalMilliseconds / 5:0.0} мс");
        Assert.True(pages > clock.ElapsedMilliseconds / 5);
    }

    /// <summary>Неявне й явне очікування разом: питаємо, чи зник елемент, якого немає.</summary>
    [Fact]
    public void MixedWaits_AbsenceTakesFullTimeout()
    {
        CartPage.Open(Driver, Url);
        var missing = By.Id("немає-такого");
        var clock = Stopwatch.StartNew();
        new WebDriverWait(Driver, TimeSpan.FromSeconds(2)).Until(d => d.FindElements(missing).Count == 0);
        var alone = clock.ElapsedMilliseconds;
        Driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(5);
        clock.Restart();
        new WebDriverWait(Driver, TimeSpan.FromSeconds(2)).Until(d => d.FindElements(missing).Count == 0);
        Print($"Елемента немає: лише явне {alone} мс, разом із неявним 5 с {clock.ElapsedMilliseconds} мс");
        Assert.True(clock.ElapsedMilliseconds > 4_900);
    }

    /// <summary>Скільки коштує чистий профіль у Selenium: щоразу новий браузер.</summary>
    [Fact]
    public void NewBrowser_Cost()
    {
        var clock = Stopwatch.StartNew();
        for (int i = 0; i < 5; i++) { using var d = Browser.Open(); d.Navigate().GoToUrl(Url + "/help"); d.Quit(); }
        Print($"Новий браузер, сторінка, закриття: {clock.ElapsedMilliseconds / 5} мс");
    }

    /// <summary>Тіньове дерево: звичайний пошук усередину не заходить.</summary>
    [Fact]
    public void ShadowDom_NeedsItsRoot()
    {
        CartPage.Open(Driver, Url);
        ((IJavaScriptExecutor)Driver).ExecuteScript("""
            const host = document.createElement('div'); host.id = 'rating';
            host.attachShadow({ mode: 'open' }).innerHTML = '<button class="star">5</button>';
            document.body.append(host);
            """);
        Assert.Empty(Driver.FindElements(By.CssSelector(".star")));
        var root = Driver.FindElement(By.Id("rating")).GetShadowRoot();
        Assert.Equal("5", root.FindElement(By.CssSelector(".star")).Text);
    }

    /// <summary>Компонент рядка: дві дії поспіль, хоча таблиця між ними перемальовується.</summary>
    [Fact]
    public async Task CartRow_RemoveTwo_NoStaleElements()
    {
        await Api.PutInCart("TEA", 1); await Api.PutInCart("COFFEE", 1); await Api.PutInCart("CUP", 1);
        var cart = CartPage.Open(Driver, Url);
        cart.Row("Чай").Remove();
        cart.Row("Кава").Remove();
        Assert.Equal(150m, cart.Row("Чашка").Price);
    }

    /// <summary>Clear() сам спричиняє подію change з порожнім значенням, і сторінка прибирає товар.</summary>
    [Fact]
    public async Task Clear_FiresChange_RowDisappears()
    {
        await Api.PutInCart("TEA", 3);
        CartPage.Open(Driver, Url);
        var wait = new WebDriverWait(Driver, TimeSpan.FromSeconds(5));
        wait.Until(d => d.FindElements(By.CssSelector("tbody input")).Count == 1);
        Driver.FindElement(By.CssSelector("tbody input")).Clear();
        wait.Until(d => d.FindElements(By.CssSelector("tbody tr")).Count == 0);
        Print("Після Clear() рядок зник із кошика");
    }

    [Fact]
    public void Exceptions_WhatBrowserSays()
    {
        void Show(string when, Action action)
        {
            var e = Record.Exception(action);
            Print($"{when}: {e?.GetType().Name}: {e?.Message.Split('\n')[0]}");
            Assert.IsAssignableFrom<WebDriverException>(e);
        }
        CartPage.Open(Driver, Url);
        Show("елемента немає", () => Driver.FindElement(By.Id("nope")));
        Show("хибний селектор", () => Driver.FindElement(By.CssSelector("[[")));
        var heading = Driver.FindElement(By.TagName("h1"));
        Driver.Navigate().Refresh();
        Show("сторінку оновлено", () => _ = heading.Text);
        Show("елемент прихований", () => Driver.FindElement(By.CssSelector(".menu li")).Click());
        ((IJavaScriptExecutor)Driver).ExecuteScript("document.body.insertAdjacentHTML('beforeend','<div style=\"position:fixed;inset:0;background:#0003\"></div>')");
        Show("елемент перекрито", () => Driver.FindElement(By.CssSelector("[data-testid=place]")).Click());
        Show("вікна немає", () => Driver.SwitchTo().Alert());
        Show("не дочекалися", () => new WebDriverWait(Driver, TimeSpan.FromMilliseconds(300)).Until(d => d.Title == "Інше"));
    }

    [Theory, InlineData("/"), InlineData("/cart"), InlineData("/login"), InlineData("/bank")]
    public void Accessibility_Report(string path)
    {
        Driver.Navigate().GoToUrl(Url + path);
        new WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.FindElements(By.CssSelector("[data-testid=spinner]")).Count == 0);
        Report(path);
    }

    /// <summary>Псуємо сторінку так, як це роблять випадково: губимо підписи, блідий текст, картинка без опису.</summary>
    [Fact]
    public void Accessibility_BrokenOnPurpose()
    {
        CartPage.Open(Driver, Url);
        ((IJavaScriptExecutor)Driver).ExecuteScript("""
            document.querySelector('#phone').closest('label').replaceWith(Object.assign(document.createElement('input'), { id: 'phone' }));
            document.querySelector('[data-testid=place]').style.background = '#c9d6e4';
            document.querySelector('main').insertAdjacentHTML('beforeend', '<img src="data:,">');
            document.documentElement.removeAttribute('lang');
            """);
        Report("/cart, зіпсована");
    }

    private void Report(string path)
    {
        var result = new AxeBuilder(Driver).WithTags("wcag2a", "wcag2aa").Analyze();
        Print($"{path}: перевірок пройдено {result.Passes.Length}, порушень {result.Violations.Length}");
        foreach (var v in result.Violations) Print($"  {v.Id} ({v.Impact}): {v.Help}; елементів {v.Nodes.Length}");
    }
}
