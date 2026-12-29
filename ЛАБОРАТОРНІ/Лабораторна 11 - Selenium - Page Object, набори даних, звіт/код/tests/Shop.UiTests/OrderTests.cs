using Shop.UiTests.Pages;

namespace Shop.UiTests;

/// <summary>ВВ-2 «Оформити замовлення» і ВВ-3 «Оплатити» очима покупця.</summary>
public class OrderTests(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Order_PaidInBank_ShowsPickupCode()
    {
        var catalog = CatalogPage.Open(Driver, Url).Add("TEA-01", times: 2);
        var order = catalog.PlaceOrder(new Buyer());
        order.State.Should().Be("Оформлене");

        order.Bank.Pay().Should().Be("Оплату прийнято");

        order.WaitForState("Оплачене");
        order.Number.Should().MatchRegex(@"^Z-\d{4,}$");
        order.Total.Should().Be("241,00 грн");
        order.PickupCode.Should().MatchRegex(@"^\d{4}$");
        order.CanPay.Should().BeFalse();
    }

    [Fact]
    public void Payment_RejectedThenApproved_OrderIsPaid()
    {
        var order = CatalogPage.Open(Driver, Url).Add("COF-01").PlaceOrder(new Buyer());

        order.Bank.Reject().Should().Be("Банк відмовив. Спробуйте ще раз");
        order.State.Should().Be("Оформлене");

        order.Bank.Pay().Should().Be("Оплату прийнято");
        order.WaitForState("Оплачене");
    }

    [Fact]
    public void Order_CancelledByBuyer_ShowsCancelledAndNoPayment()
    {
        var order = CatalogPage.Open(Driver, Url).Add("CHO-01").PlaceOrder(new Buyer());
        var number = order.Number;                   // доки діалог відкритий, сторінка мовчить

        var question = order.AskToCancel();
        question.Text.Should().Be($"Скасувати замовлення {number}?");
        question.Accept();

        order.WaitForState("Скасоване");
        order.CanCancel.Should().BeFalse();
        order.CanPay.Should().BeFalse();
    }
}
