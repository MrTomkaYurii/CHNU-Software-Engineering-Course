namespace Shop.UiTests.Pages;

/// <summary>Банк у кадрі. Клас сам заходить у кадр і сам виходить, навіть після невдачі.</summary>
public sealed class BankFrame(IWebDriver driver) : PageBase(driver)
{
    public string Pay() => Answer("bank-pay", "сплатити");
    public string Reject() => Answer("bank-reject", "відхилити");

    private string Answer(string button, string what)
    {
        Journal.Write("У банку: " + what);
        Driver.SwitchTo().Frame(Visible(Test("bank-frame")));
        try
        {
            var result = Driver.FindElement(Test("bank-result"));
            var before = result.GetDomProperty("textContent");           // там може бути стара відповідь
            Visible(Test(button)).Click();
            Wait(_ => result.GetDomProperty("textContent") != before, "відповідь банку");
            return result.GetDomProperty("textContent")!;
        }
        finally
        {
            Driver.SwitchTo().DefaultContent();
        }
    }
}
