namespace Shop.UiTests.Pages;

/// <summary>Банк у кадрі. Клас сам заходить у кадр і завжди виходить.</summary>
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
            var before = Read("bank-result");          // там може бути стара відповідь
            Visible(Test(button)).Click();
            return Wait(_ => Read("bank-result") is var now && now != before ? now : null,
                "відповідь банку")!;
        }
        finally
        {
            Driver.SwitchTo().DefaultContent();
        }
    }
}
