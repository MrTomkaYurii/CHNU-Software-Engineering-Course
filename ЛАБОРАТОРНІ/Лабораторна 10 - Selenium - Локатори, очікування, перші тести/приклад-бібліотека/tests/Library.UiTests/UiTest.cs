using OpenQA.Selenium.Chrome;

namespace Library.UiTests;

/// <summary>Основа тестів: свій браузер кожному, очікування в одному місці.</summary>
public abstract class UiTest : IDisposable
{
    protected IWebDriver Driver { get; }
    protected string Url { get; }

    protected UiTest(LibraryServer server)
    {
        Url = server.Url;
        var options = new ChromeOptions();
        options.AddArgument("--window-size=1200,900");       // однаково в усіх
        Driver = new ChromeDriver(options);
        Driver.Manage().Timeouts().PageLoad = TimeSpan.FromSeconds(30);
    }

    public void Dispose()
    {
        Driver.Quit();                                       // навіть якщо тест упав
        GC.SuppressFinalize(this);
    }

    protected static By Test(string id) => By.CssSelector($"[data-testid='{id}']");

    /// <summary>Чекає, доки умова поверне не null і не false.</summary>
    protected T Wait<T>(Func<IWebDriver, T> condition, string what)
    {
        var wait = new WebDriverWait(Driver, TimeSpan.FromSeconds(10))
        {
            Message = "Не дочекалися: " + what,
            PollingInterval = TimeSpan.FromMilliseconds(100)
        };
        // Сторінка саме перемальовує рядок, який ми читаємо: спитаємо ще раз.
        wait.IgnoreExceptionTypes(typeof(StaleElementReferenceException));
        return wait.Until(condition)!;
    }

    protected IWebElement Visible(By by) =>
        Wait(d => d.FindElements(by).FirstOrDefault(e => e.Displayed), "видимий " + by)!;

    protected void WaitForText(By by, string text) =>
        Wait(d => d.FindElement(by).Text == text, $"текст «{text}» в елементі {by}");
}
