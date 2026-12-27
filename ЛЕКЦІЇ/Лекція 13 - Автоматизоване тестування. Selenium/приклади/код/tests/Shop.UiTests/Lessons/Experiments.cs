using System.Diagnostics;
using OpenQA.Selenium.Support.UI;

namespace Shop.UiTests.Lessons;

/// <summary>Досліди, числа яких наведено в лекції. Вони друкують таблиці й перевіряють лише головний висновок.</summary>
[Trait("Навіщо", "Дослід")]
public class Experiments(ShopServer server) : UiTest(server)
{
    private void Print(string line) => TestContext.Current.TestOutputHelper!.WriteLine(line);

    /// <summary>Вісім способів знайти кнопку «додати чай» і чотири зміни сторінки. Хто вижив?</summary>
    [Fact]
    public void Locators_AfterRedesign()
    {
        (string Name, By By)[] locators =
        [
            ("Абсолютний XPath", By.XPath("/html/body/main/div/article[1]/button")),
            ("Згенерований id", By.Id("el-1041")),
            ("Класи стилів", By.CssSelector(".card > .btn-primary")),
            ("Порядковий номер", By.CssSelector("article:nth-of-type(1) button")),
            ("Текст кнопки", By.XPath("(//button[text()='У кошик'])[1]")),
            ("Назва товару, потім кнопка", By.XPath("//article[h3='Чай']//button")),
            ("aria-label", By.CssSelector("button[aria-label='Додати Чай']")),
            ("data-testid", By.CssSelector("[data-testid='add-TEA']"))
        ];
        string[] changes = ["", "styles", "layout", "text", "ids"];
        var survived = locators.ToDictionary(l => l.Name, _ => new List<bool>());
        foreach (var change in changes)
        {
            Driver.Navigate().GoToUrl($"{Url}/?change={change}");
            new WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.FindElements(By.CssSelector("[data-testid^=add-]")).Count == 5);
            foreach (var (name, by) in locators)
                survived[name].Add(Driver.FindElements(by).FirstOrDefault()?.GetAttribute("data-testid") == "add-TEA");
        }
        Print("Локатор                       до  стилі  будова  текст  нові id");
        foreach (var (name, r) in survived) Print($"{name,-28} {string.Join("     ", r.Select(x => x ? "+" : "-"))}");
        Assert.All(survived.Values, r => Assert.True(r[0]));
        Assert.All(survived["data-testid"], Assert.True);
    }

    /// <summary>Сторінка відповідає за випадкові 100-1500 мс. Скільки разів із двадцяти тест устигне й скільки чекатиме?</summary>
    [Theory]
    [InlineData("без очікування"), InlineData("Sleep 500"), InlineData("Sleep 1000"), InlineData("Sleep 2000"), InlineData("неявне 5 с"), InlineData("явне 5 с")]
    public void Waits_TwentyRuns(string way)
    {
        int ok = 0;
        var clock = new Stopwatch();
        if (way.StartsWith("неявне")) Driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(5);
        for (int i = 0; i < 20; i++)
        {
            Driver.Navigate().GoToUrl(Url + "/?delay=100-1500");
            clock.Start();
            try
            {
                var button = By.CssSelector("[data-testid=add-TEA]");
                if (way.StartsWith("Sleep")) Thread.Sleep(int.Parse(way[6..]));
                if (way.StartsWith("явне")) new WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.FindElements(button).Count > 0);
                Driver.FindElement(button).Click();
                ok++;
            }
            catch (NoSuchElementException) { }
            clock.Stop();
        }
        Print($"{way,-16} успішно {ok,2} з 20, у середньому {clock.ElapsedMilliseconds / 20} мс");
        if (way.StartsWith("явне")) Assert.Equal(20, ok);
    }
}
