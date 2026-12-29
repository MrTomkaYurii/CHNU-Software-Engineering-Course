namespace Shop.UiTests.Practice;

/// <summary>Крок 8. Кадр, діалог, друга вкладка: куди зараз дивиться драйвер.</summary>
public class ContextTests : UiTest
{
    public ContextTests(ShopServer server) : base(server)
    {
        Driver.Navigate().GoToUrl(Url);
        Visible(Test("add-CHO-01")).Click();
        Driver.FindElement(Test("name")).SendKeys("Олена");
        Driver.FindElement(Test("phone")).SendKeys("+380501234567");
        Driver.FindElement(Test("email")).SendKeys("olena@example.com");
        Driver.FindElement(Test("place-order")).Click();
        WaitForText(Test("order-state"), "Оформлене");
    }

    [Fact]
    public void Frame_ButtonIsFoundOnlyInside()
    {
        var frame = Visible(Test("bank-frame"));
        Driver.FindElements(Test("bank-pay")).Should().BeEmpty();    // зовні кнопки «немає»

        Driver.SwitchTo().Frame(frame);
        Visible(Test("bank-pay"));                                       // а всередині є
        Driver.FindElements(Test("order-state")).Should().BeEmpty();  // зате решти немає

        Driver.SwitchTo().DefaultContent();
        Driver.FindElements(Test("order-state")).Should().HaveCount(1);
    }

    [Fact]
    public void Dialog_Dismissed_OrderStays()
    {
        Visible(Test("cancel-order")).Click();

        var dialog = Wait(d => d.SwitchTo().Alert(), "запитання про скасування");
        dialog.Text.Should().StartWith("Скасувати замовлення Z-");
        dialog.Dismiss();                                    // «Скасувати» в самому діалозі

        Driver.FindElement(Test("order-state")).Text.Should().Be("Оформлене");
    }

    [Fact]
    public void Dialog_Unanswered_FailsTheNextCommand()
    {
        Visible(Test("cancel-order")).Click();

        var reading = () => Driver.Title;

        reading.Should().Throw<UnhandledAlertException>();
        reading.Should().NotThrow();                     // драйвер сам натиснув «Скасувати»
        Driver.FindElement(Test("order-state")).Text.Should().Be("Оформлене");
    }

    [Fact]
    public void Order_OpenedInNewTab_IsNotShownToStranger()
    {
        var address = Driver.Url;
        var buyer = Driver.CurrentWindowHandle;

        Driver.SwitchTo().NewWindow(WindowType.Tab);        // нова вкладка не знає телефону
        Driver.Navigate().GoToUrl(address);
        Wait(d => d.FindElement(Test("error")).Text != "", "пояснення");
        Driver.FindElement(Test("order-state")).Text.Should().BeEmpty();
        Driver.Close();                                           // закрити лише цю вкладку

        Driver.SwitchTo().Window(buyer);                    // і назвати, куди дивитися далі
        Driver.FindElement(Test("order-state")).Text.Should().Be("Оформлене");
    }
}
