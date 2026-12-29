namespace Shop.UiTests.Pages;

/// <summary>Діалог браузера: alert, confirm або prompt.</summary>
public sealed class Question(IWebDriver driver) : PageBase(driver)
{
    public string Text => Dialog.Text!;

    private IAlert Dialog => Wait(d => d.SwitchTo().Alert(), "діалог");

    public void Accept()
    {
        Journal.Write("У діалозі: ОК");
        Dialog.Accept();
    }

    public void Dismiss()
    {
        Journal.Write("У діалозі: Скасувати");
        Dialog.Dismiss();
    }

    public void Answer(string text)
    {
        Journal.Write($"У діалозі: «{text}», ОК");
        var dialog = Dialog;
        dialog.SendKeys(text);
        dialog.Accept();
    }
}
