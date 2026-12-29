namespace Shop.UiTests.Pages;

/// <summary>Сторінка /order.html: стан, оплата, скасування (ВВ-3, ВВ-7).</summary>
public sealed class OrderPage : PageBase
{
    private OrderPage(IWebDriver driver) : base(driver) { }

    public string Number => Read("order-number");
    public string State => Read("order-state");
    public string Total => Read("order-total");
    public string PickupCode => Read("pickup-code");
    public bool CanPay => Driver.FindElement(Test("bank-frame")).Displayed;
    public bool CanCancel => Driver.FindElement(Test("cancel-order")).Displayed;
    public BankFrame Bank => new(Driver);

    /// <summary>Чекає, доки сторінку замовлення відкрито й заповнено.</summary>
    public static OrderPage Arrived(IWebDriver driver)
    {
        var page = new OrderPage(driver);
        page.Wait(_ => page.State != "", "сторінка замовлення зі станом");
        Journal.Write($"Замовлення {page.Number}: {page.State}");
        return page;
    }

    public OrderPage WaitForState(string state)
    {
        Wait(_ => State == state, $"стан «{state}»");
        Journal.Write($"Стан: {state}");
        return this;
    }

    public Question AskToCancel()
    {
        Journal.Write("Скасувати замовлення");
        Visible(Test("cancel-order")).Click();
        return new Question(Driver);
    }
}
