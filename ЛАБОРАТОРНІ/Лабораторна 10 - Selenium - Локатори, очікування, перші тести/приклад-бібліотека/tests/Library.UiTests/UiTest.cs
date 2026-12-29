using OpenQA.Selenium.Chrome;

namespace Library.UiTests;

/// <summary>Основа тестів інтерфейсу: свій браузер для кожного тесту й одне місце для очікувань.</summary>
public abstract class UiTest : IDisposable
{
    protected IWebDriver Driver { get; }
    protected string Url { get; }

    protected UiTest(LibraryServer server)
    {
        Url = server.Url;
        var options = new ChromeOptions();
        options.AddArgument("--window-size=1200,900");       // однаково на кожному комп'ютері
        Driver = new ChromeDriver(options);
        Driver.Manage().Timeouts().PageLoad = TimeSpan.FromSeconds(30);
    }

    public void Dispose()
    {
        Driver.Quit();                                       // браузер і драйвер, навіть після падіння
        GC.SuppressFinalize(this);
    }

    protected static By Test(string id) => By.CssSelector($"[data-testid='{id}']");

    /// <summary>Чекає, доки умова поверне щось, крім null і false, і віддає це значення.</summary>
    protected T Wait<T>(Func<IWebDriver, T> condition, string what)
    {
        var wait = new WebDriverWait(Driver, TimeSpan.FromSeconds(10)) { Message = "Не дочекалися: " + what };
        wait.PollingInterval = TimeSpan.FromMilliseconds(100);
        wait.IgnoreExceptionTypes(typeof(StaleElementReferenceException));   // рядок саме перемальовують
        return wait.Until(condition)!;
    }

    protected IWebElement Visible(By by) =>
        Wait(d => d.FindElements(by).FirstOrDefault(e => e.Displayed), "видимий елемент " + by)!;

    protected void WaitForText(By by, string text) =>
        Wait(d => d.FindElement(by).Text == text, $"текст «{text}» в елементі {by}");
}
