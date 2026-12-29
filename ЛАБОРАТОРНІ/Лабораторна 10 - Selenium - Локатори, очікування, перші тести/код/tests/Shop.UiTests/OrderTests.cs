namespace Shop.UiTests;

/// <summary>ВВ-2 «Оформити замовлення» та ВВ-3 «Оплатити замовлення» очима покупця.</summary>
public class OrderTests(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Order_PaidInBank_ShowsPickupCode()
    {
        OpenCatalog();
        PutInCart("TEA-01", times: 2);
        PlaceOrder("+380501234567");
        WaitForText(Test("order-state"), "Оформлене");

        AnswerInBank("bank-pay", "Оплату прийнято");

        WaitForText(Test("order-state"), "Оплачене");
        Driver.FindElement(Test("order-number")).Text.Should().MatchRegex(@"^Z-\d{4,}$");
        Driver.FindElement(Test("order-total")).Text.Should().Be("241,00 грн");
        Driver.FindElement(Test("pickup-code")).Text.Should().MatchRegex(@"^\d{4}$");
        Driver.FindElement(By.Id("payment")).Displayed.Should().BeFalse();
    }

    [Fact]
    public void Order_WrongPhone_ExplainsAndKeepsCart()
    {
        OpenCatalog();
        PutInCart("CHO-01");
        PlaceOrder("0501234567");

        WaitForText(Test("error"), "Номер телефону має вигляд +380XXXXXXXXX");
        Driver.Url.Should().Be(Url + "/");                                   // лишилися на місці
        Driver.FindElements(Test("cart-CHO-01")).Should().HaveCount(1);      // кошик не зник
        Driver.FindElement(Test("name")).GetDomProperty("value").Should().Be("Олена");
    }

    [Fact]
    public void Order_MoreThanInStock_NamesShortage()
    {
        OpenCatalog();
        PutInCart("TEA-02", times: 3);                                       // на полиці лише два
        PlaceOrder("+380501234567");

        WaitForText(Test("error"), "Бракує товару: TEA-02 (є 2)");
        Driver.Url.Should().Be(Url + "/");
    }

    [Fact]
    public void Payment_RejectedThenApproved_OrderIsPaid()
    {
        OpenCatalog();
        PutInCart("COF-01");
        PlaceOrder("+380501234567");

        AnswerInBank("bank-reject", "Банк відмовив. Спробуйте ще раз");
        Driver.FindElement(Test("order-state")).Text.Should().Be("Оформлене");

        AnswerInBank("bank-pay", "Оплату прийнято");
        WaitForText(Test("order-state"), "Оплачене");
    }

    [Fact]
    public void Order_CancelledByBuyer_ShowsCancelledAndNoPayment()
    {
        OpenCatalog();
        PutInCart("CHO-01");
        PlaceOrder("+380501234567");
        Visible(Test("cancel-order")).Click();                               // тут відкривається confirm

        var dialog = Wait(d => d.SwitchTo().Alert(), "запитання про скасування");
        dialog.Text.Should().StartWith("Скасувати замовлення Z-");
        dialog.Accept();

        WaitForText(Test("order-state"), "Скасоване");
        Driver.FindElement(Test("cancel-order")).Displayed.Should().BeFalse();
        Driver.FindElement(By.Id("payment")).Displayed.Should().BeFalse();
    }

    private void OpenCatalog() => Driver.Navigate().GoToUrl(Url);

    private void PutInCart(string sku, int times = 1)
    {
        for (var i = 0; i < times; i++)
            Visible(Test("add-" + sku)).Click();
    }

    private void PlaceOrder(string phone)
    {
        Driver.FindElement(Test("name")).SendKeys("Олена");
        Driver.FindElement(Test("phone")).SendKeys(phone);
        Driver.FindElement(Test("email")).SendKeys("olena@example.com");
        Driver.FindElement(Test("place-order")).Click();
    }

    private void AnswerInBank(string button, string answer)
    {
        Driver.SwitchTo().Frame(Visible(Test("bank-frame")));
        Visible(Test(button)).Click();
        WaitForText(Test("bank-result"), answer);
        Driver.SwitchTo().DefaultContent();                                  // назад на сторінку магазину
    }
}
