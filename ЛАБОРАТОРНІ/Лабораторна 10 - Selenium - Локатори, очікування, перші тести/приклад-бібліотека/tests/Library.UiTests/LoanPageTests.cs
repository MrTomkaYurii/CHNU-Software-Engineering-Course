namespace Library.UiTests;

public class LoanPageTests(LibraryServer server) : UiTest(server)
{
    [Fact]
    public void Lend_NamedBook_AppearsInTheList()
    {
        Driver.Navigate().GoToUrl(Url);
        Driver.FindElement(Test("book")).SendKeys("Кобзар");
        Driver.FindElement(Test("lend")).Click();

        var row = Visible(By.CssSelector("[data-testid^='loan-']"));
        row.Text.Should().StartWith("Кобзар до ");
        Driver.FindElement(Test("error")).Text.Should().BeEmpty();
    }

    [Fact]
    public void Lend_NoName_ExplainsAndAddsNothing()
    {
        Driver.Navigate().GoToUrl(Url);
        Driver.FindElement(Test("lend")).Click();

        WaitForText(Test("error"), "Вкажіть назву книжки");
        Driver.FindElements(By.CssSelector("[data-testid^='loan-']")).Should().BeEmpty();
    }
}
