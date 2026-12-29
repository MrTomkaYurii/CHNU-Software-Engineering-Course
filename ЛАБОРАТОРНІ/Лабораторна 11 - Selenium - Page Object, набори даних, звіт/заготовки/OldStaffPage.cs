// Зразок для завдання 2. Так писали класи сторінок у посібниках 2019 року,
// зокрема в нашому практичному занятті 12-02. Обидва тести зелені
// й звітують про успіх. Чи справді?
using OpenQA.Selenium.Support.UI;

namespace Shop.UiTests;

public class OldStaffPage
{
    public IWebDriver driver;
    int timeout = 10000; // in milliseconds

    public IWebElement elem_user_name;
    public IWebElement elem_password;
    public IWebElement elem_login_button;
    public IWebElement elem_error;

    public OldStaffPage(IWebDriver driver, string url)
    {
        this.driver = driver;
        driver.Navigate().GoToUrl(url + "/staff.html");
        elem_user_name = driver.FindElement(By.XPath("/html/body/main/form/input[1]"));
        elem_password = driver.FindElement(By.XPath("/html/body/main/form/input[2]"));
        elem_login_button = driver.FindElement(By.XPath("//*[@id='login']/p/button"));
        elem_error = driver.FindElement(By.ClassName("error"));
    }

    async void async_delay(int delay)
    {
        await Task.Delay(delay);
    }

    public void wait_page_completion()
    {
        var wait = new WebDriverWait(driver, TimeSpan.FromMilliseconds(timeout));
        // Wait for the page to load
        wait.Until(d => ((IJavaScriptExecutor)d).ExecuteScript("return document.readyState")!
            .Equals("complete"));
    }

    public void send_user_name(string user_name)
    {
        elem_user_name.SendKeys(user_name);
        async_delay(50);
    }

    public void send_password(string password)
    {
        elem_password.SendKeys(password);
        async_delay(50);
    }

    public void click_login_button(bool expect_success)
    {
        elem_login_button.Click();
        wait_page_completion();
        // Now we have logged in, check the title of the page
        if (expect_success)
        {
            if (driver.Title == "Каса · Система замовлень")
                Journal.Write("Login successful");
        }
        else
        {
            Journal.Write("Login failed as expected. Message: " + elem_error.Text);
        }
    }

    public string get_order_state(string number)
    {
        return driver.FindElement(By.XPath("//tr[td='" + number + "']/td[4]")).Text;
    }
}

public class OldStaffTests(ShopServer server) : UiTest(server)
{
    [Fact]
    public void Login_Test()
    {
        OldStaffPage page = new OldStaffPage(Driver, Url);
        page.send_user_name("cashier1");
        page.send_password("shop-2026");
        page.click_login_button(true);
    }

    [Fact]
    public void Login_Wrong_Test()
    {
        OldStaffPage page = new OldStaffPage(Driver, Url);
        page.send_user_name("cashier1");
        page.send_password("shop-2026");
        page.click_login_button(false);
    }
}
