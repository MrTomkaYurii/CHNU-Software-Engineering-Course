using System.Threading;
using OpenQA.Selenium;
using OpenQA.Selenium.Chrome;

namespace Shop.UiTests.Practice;

// Завдання 3. Так писали тести за посібниками 2019 року. Тест зелений. Чим він поганий?
// Потрібен застосунок, запущений окремо: dotnet run --project src/Shop.Api
public class OldStyleTest
{
    static IWebDriver driver = new ChromeDriver();

    [Fact]
    public void Test1()
    {
        driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(10);
        driver.Manage().Window.Maximize();
        driver.Url = "http://localhost:5080/";
        Thread.Sleep(2000);

        driver.FindElement(
            By.XPath("/html/body/main/section[1]/table/tbody/tr[4]/td[4]/button")).Click();
        driver.FindElement(By.XPath("//*[@id='checkout']/input[1]")).SendKeys("Test");
        driver.FindElement(By.XPath("//*[@id='checkout']/input[2]")).SendKeys("+380501234567");
        driver.FindElement(By.XPath("//*[@id='checkout']/input[3]")).SendKeys("test@test.com");
        driver.FindElement(By.XPath("//*[@id='checkout']/input[3]")).Submit();
        Thread.Sleep(3000);

        driver.SwitchTo().Frame(0);
        driver.FindElement(By.ClassName("quiet")).Click();
        Thread.Sleep(1000);

        Console.WriteLine("Тест пройдено");
        driver.Close();
    }
}
