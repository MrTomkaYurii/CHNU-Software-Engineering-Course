namespace Shop.UiTests.Practice;

/// <summary>
/// Крок 6. Дослід: чи знайде локатор ту саму кнопку «додати чай» після зміни сторінки.
/// Це не перевірка застосунку, тому тест явний: сам він не запускається.
/// </summary>
public class LocatorExperiment(ShopServer server, ITestOutputHelper output) : UiTest(server)
{
    private static readonly (string Name, By By)[] Locators =
    [
        ("Повний шлях",
            By.XPath("/html/body/main/section[1]/table/tbody/tr[4]/td[4]/button")),
        ("Порядковий номер", By.CssSelector("#catalog tr:nth-child(4) button")),
        ("Клас",             By.XPath("(//button[@class='quiet'])[4]")),
        ("Текст кнопки",     By.XPath("(//button[text()='У кошик'])[4]")),
        ("Рядок за назвою",  By.XPath("//tr[td='Чай карпатський']//button")),
        ("data-testid",      By.CssSelector("[data-testid='add-TEA-01']"))
    ];

    // Зміни, які дизайнер чи редактор може зробити завтра. Поведінка сторінки та сама.
    private static readonly (string Name, string Script)[] Changes =
    [
        ("Без змін", ""),
        ("Стилі", """
            document.querySelectorAll('.quiet').forEach(b => b.className = 'btn-light');
            """),
        ("Будова", """
            const row = document.querySelector('#catalog tr').cloneNode(true);
            row.dataset.testid = 'product-NEW-01';
            row.cells[0].textContent = 'Новинка тижня';
            row.querySelector('button').dataset.testid = 'add-NEW-01';
            document.querySelector('#catalog').prepend(row);
            """),
        ("Текст", """
            const buttons = document.querySelectorAll('#catalog button');
            buttons.forEach(b => b.textContent = 'Купити');
            """),
        ("Назва товару", """
            const cell = document.querySelector('[data-testid=product-TEA-01] td');
            cell.textContent = 'Чай карпатський, 100 г';
            """)
    ];

    [Fact(Explicit = true)]
    public void WhichLocatorsSurvive()
    {
        foreach (var (change, script) in Changes)
        {
            Driver.Navigate().GoToUrl(Url);
            var button = Visible(Test("add-TEA-01"));                    // еталон
            ((IJavaScriptExecutor)Driver).ExecuteScript(script);

            output.WriteLine(change);
            foreach (var (name, by) in Locators)
            {
                var found = Driver.FindElements(by).FirstOrDefault();
                var verdict = found is null ? "не знайшов"
                    : found.Equals(button) ? "та сама" : "ІНША КНОПКА";
                output.WriteLine($"    {name,-18}{verdict}");
            }
        }
    }
}
