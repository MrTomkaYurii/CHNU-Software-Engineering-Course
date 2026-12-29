namespace Shop.UiTests.Pages;

/// <summary>
/// Рядок кошика. Пам'ятає артикул, а не елемент: сторінка щоразу малює рядки заново.
/// </summary>
public sealed class CartRow(IWebDriver driver, string sku) : PageBase(driver)
{
    public bool Exists => Driver.FindElements(Test("cart-" + sku)).Count > 0;

    public int Quantity =>
        int.Parse(Driver.FindElement(Test("quantity-" + sku)).GetDomProperty("value")!);

    public void SetQuantity(int quantity)
    {
        Journal.Write($"Змінити кількість {sku} на {quantity}");
        var field = Visible(Test("quantity-" + sku));
        field.SendKeys(Keys.Control + "a");
        field.SendKeys(quantity + Keys.Tab);
        Wait(_ => IsGone(field), "перемальований кошик");
    }

    public void Remove()
    {
        Journal.Write($"Вилучити {sku} з кошика");
        Visible(Test("remove-" + sku)).Click();
        Wait(_ => !Exists, $"зникнення {sku} з кошика");
    }
}
