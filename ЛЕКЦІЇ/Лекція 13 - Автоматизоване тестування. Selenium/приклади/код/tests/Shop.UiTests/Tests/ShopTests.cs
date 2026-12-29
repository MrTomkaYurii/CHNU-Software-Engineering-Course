using Shop.UiTests.Pages;

namespace Shop.UiTests.Tests;

public class CatalogTests(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Catalog_ShowsAllProducts() =>
        Assert.Equal(["Чай", "Кава", "Чашка", "Чайник", "Сервіз"], CatalogPage.Open(Driver, Url).Names);

    [Fact]
    public void Search_ByPartOfName_FiltersList() =>
        Assert.Equal(["Чай", "Чайник"], CatalogPage.Open(Driver, Url).Search("чай").Names);

    [Fact]
    public void Menu_Hover_OpensCategory() =>
        Assert.Equal(["Чай", "Кава"], CatalogPage.Open(Driver, Url).Header.OpenCategory("Напої").Names);

    [Fact]
    public void Add_TwoProducts_CounterGrows()
    {
        var page = CatalogPage.Open(Driver, Url).Add("TEA").Add("CUP");
        page.Header.WaitForCartCount(2);
    }
}

public class LoginTests(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Login_RightPassword_ShowsEmail()
    {
        var page = LoginPage.Open(Driver, Url).SignIn("olena@example.com", "correct-horse");
        Assert.Contains("Чай", page.Names);
        Assert.Equal("olena@example.com", page.Header.User);
    }

    [Theory]
    [InlineData("olena@example.com", "wrong")]
    [InlineData("olena@example.com", "")]
    public void Login_WrongPassword_ShowsError(string email, string password)
    {
        var page = LoginPage.Open(Driver, Url);
        page.SignIn(email, password);
        Assert.Equal("Хибна пошта або пароль", page.Error);
    }
}

public class OrderTests(ShopServer server) : UiTest(server)
{
    private const string Store = "Чернівці, Головна 45";

    [Fact]
    public async Task Cart_ChangeQuantity_TotalWithDiscount()
    {
        await Api.PutInCart("SET", 1);
        Assert.Equal(9_000m, CartPage.Open(Driver, Url).SetQuantity("Сервіз", 2).Total);
    }

    public static TheoryData<string, string, string> BadForms =>
        new(System.Text.Json.JsonSerializer.Deserialize<BadForm[]>(File.ReadAllText("Data/bad-forms.json"))!.Select(f => (f.phone, f.store, f.message)));

    private record BadForm(string phone, string store, string message);

    [Theory, MemberData(nameof(BadForms))]
    public async Task Order_BadForm_ExplainsWhatIsWrong(string phone, string store, string message)
    {
        await Api.PutInCart("TEA", 1);
        Assert.Equal(message, CartPage.Open(Driver, Url).FillOrder(phone, store).Submit().Message);
    }

    [Fact]
    public async Task Order_PayByCard_AcceptedAfterBank()
    {
        await Api.PutInCart("TEA", 2);

        CartPage.Open(Driver, Url).FillOrder("+380501234567", Store, card: true).Submit().PayInBank("0000").WaitForMessage("прийнято");

        var number = Driver.FindElement(By.CssSelector("[data-testid=message]")).Text.Split(' ')[1];
        Assert.Equal("Оплачене", OrdersPage.Open(Driver, Url).Cell(number, "Стан"));
    }

    [Fact]
    public async Task Order_Cancel_AsksAndChangesState()
    {
        await Api.PutInCart("TEA", 1);
        var number = await Api.PlaceOrder();

        var page = OrdersPage.Open(Driver, Url);
        var question = page.AskToCancel(number);
        Assert.Equal($"Скасувати замовлення {number}?", question.Text);
        question.Accept();

        page.WaitForState(number, "Скасоване");
    }

    [Fact]
    public void Cart_UploadFile_ShowsItsName()
    {
        CartPage.Open(Driver, Url);
        Driver.FindElement(By.Id("file")).SendKeys(Path.GetFullPath("Data/bad-forms.json"));
        Assert.Equal("Додано: bad-forms.json", Driver.FindElement(By.CssSelector("[data-testid=file-name]")).Text);
    }

    [Fact]
    public void Help_OpensInNewTab()
    {
        CartPage.Open(Driver, Url);
        var first = Driver.CurrentWindowHandle;
        Driver.FindElement(By.LinkText("Довідка")).Click();
        new OpenQA.Selenium.Support.UI.WebDriverWait(Driver, TimeSpan.FromSeconds(5)).Until(d => d.WindowHandles.Count == 2);
        Driver.SwitchTo().Window(Driver.WindowHandles.Single(h => h != first));
        Assert.Equal("Довідка", Driver.FindElement(By.TagName("h1")).Text);
    }
}
