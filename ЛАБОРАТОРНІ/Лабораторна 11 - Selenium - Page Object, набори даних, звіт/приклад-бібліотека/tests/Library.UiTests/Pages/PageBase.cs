namespace Library.UiTests.Pages;

/// <summary>Спільне для сторінок: пошук, очікування. Тверджень тут немає.</summary>
public abstract class PageBase(IWebDriver driver)
{
    protected IWebDriver Driver { get; } = driver;

    protected static By Test(string id) => By.CssSelector($"[data-testid='{id}']");

    /// <summary>Чекає, доки умова поверне не null і не false.</summary>
    protected T Wait<T>(Func<IWebDriver, T> condition, string what)
    {
        var wait = new WebDriverWait(Driver, TimeSpan.FromSeconds(10))
        {
            Message = "Не дочекалися: " + what,
            PollingInterval = TimeSpan.FromMilliseconds(100)
        };
        // Сторінка саме перемальовується або змінюється іншою: спитаємо ще раз.
        wait.IgnoreExceptionTypes(
            typeof(StaleElementReferenceException), typeof(UnknownErrorException));
        return wait.Until(condition)!;
    }

    protected IWebElement Visible(By by) =>
        Wait(d => d.FindElements(by).FirstOrDefault(e => e.Displayed), "видимий " + by)!;

    protected string Read(string id) => Driver.FindElement(Test(id)).Text;

    protected void Fill(string id, string text)
    {
        var field = Visible(Test(id));
        field.SendKeys(Keys.Control + "a");
        field.SendKeys(Keys.Delete + text);
    }

    /// <summary>Сторінка прибрала цей елемент або замінила його новим.</summary>
    protected static bool IsGone(IWebElement element)
    {
        try { return !element.Displayed; }
        catch (StaleElementReferenceException) { return true; }
    }
}

