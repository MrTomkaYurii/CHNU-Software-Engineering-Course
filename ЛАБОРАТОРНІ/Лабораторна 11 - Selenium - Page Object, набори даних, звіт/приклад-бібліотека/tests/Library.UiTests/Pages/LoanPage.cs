namespace Library.UiTests.Pages;

/// <summary>Сторінка «Видача книжки».</summary>
public sealed class LoanPage : PageBase
{
    private LoanPage(IWebDriver driver) : base(driver) { }

    public string Message => Read("error");

    public IReadOnlyList<string> Loans =>
        Driver.FindElements(By.CssSelector("[data-testid^='loan-']"))
            .Select(row => row.Text).ToList();

    public static LoanPage Open(IWebDriver driver, string url)
    {
        Journal.Write("Відкрити видачу книжок");
        driver.Navigate().GoToUrl(url);
        return new LoanPage(driver);
    }

    public LoanPage Lend(string book)
    {
        var before = Loans.Count;
        Submit(book);
        Wait(_ => Loans.Count > before, $"нова позика «{book}»");
        return this;
    }

    public LoanPage LendRefused(string book)
    {
        Submit(book);
        Wait(_ => Message != "", "пояснення відмови");
        return this;
    }

    private void Submit(string book)
    {
        Journal.Write($"Видати книжку «{book}»");
        Fill("book", book);
        Visible(Test("lend")).Click();
    }
}
