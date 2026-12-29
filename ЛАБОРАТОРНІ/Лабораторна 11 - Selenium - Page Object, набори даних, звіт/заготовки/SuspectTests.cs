using Shop.UiTests.Pages;

namespace Shop.UiTests;

/// <summary>Чотири тести, яким колеги не довіряють: «то проходять, то ні».</summary>
public class SuspectTests(ShopServer server) : UiTest(server)
{
    [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
    public void S1_Order_Paid_StateIsPaid(int _)
    {
        var order = CatalogPage.Open(Driver, Url).Add("CHO-01").PlaceOrder(new Buyer());

        order.Bank.Pay();

        order.State.Should().Be("Оплачене");
    }

    [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
    public void S2_LastHoney_CanBeOrdered(int _)
    {
        var order = CatalogPage.Open(Driver, Url).Add("HON-01").PlaceOrder(new Buyer());

        order.State.Should().Be("Оформлене");
    }

    [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
    public void S3_NewBuyer_CanOrder(int _)
    {
        var phone = "+380" + Random.Shared.Next(1_000_000_000);         // щоразу інший покупець

        var order = CatalogPage.Open(Driver, Url).Add("CHO-01").PlaceOrder(new Buyer(Phone: phone));

        order.State.Should().Be("Оформлене");
    }

    [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
    public void S4_StoreChangedTwice_FirstStoreIsShown(int _)
    {
        var catalog = CatalogPage.Open(Driver, Url);
        var store = new SelectElement(Driver.FindElement(By.Id("store")));

        store.SelectByText("№ 2, вул. Руська");                         // покупець помилився
        store.SelectByText("№ 1, вул. Головна");                        // і одразу виправився

        Thread.Sleep(1000);                                             // щоб напевно встигло
        catalog.Availability("CUP-01").Should().Be("немає");
    }
}
