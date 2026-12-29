using System.Diagnostics;
using OpenQA.Selenium.Chromium;

namespace Shop.UiTests.Practice;

/// <summary>
/// Крок 6. Дослід: двадцять разів відкрити каталог через повільну мережу й натиснути «У кошик».
/// Затримка щоразу інша, від 100 до 900 мс, але послідовність та сама для кожного способу.
/// </summary>
public class WaitExperiment(ShopServer server, ITestOutputHelper output) : UiTest(server)
{
    private const int Runs = 20;
    private const long Fast = 10_000_000;                                // байтів за секунду: заважає лише затримка

    [Fact(Explicit = true)]
    public void WaysToWait()
    {
        Try("Не чекати", _ => { });
        Try("Sleep 300 мс", _ => Thread.Sleep(300));
        Try("Sleep 600 мс", _ => Thread.Sleep(600));
        Try("Sleep 1000 мс", _ => Thread.Sleep(1000));

        Driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(10);
        Try("Неявне", _ => { });
        Driver.Manage().Timeouts().ImplicitWait = TimeSpan.Zero;

        Try("Явне", by => Visible(by));
    }

    [Fact(Explicit = true)]
    public void AbsentElement_WithAndWithoutImplicitWait()
    {
        Driver.Navigate().GoToUrl(Url);

        Measure("Явне, а неявне вимкнено");
        Driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(5);
        Measure("Явне разом із неявним на 5 с");

        void Measure(string name)
        {
            var clock = Stopwatch.StartNew();
            Wait(d => d.FindElements(Test("spinner")).Count == 0, "відсутність елемента");
            output.WriteLine($"{name,-30}{clock.ElapsedMilliseconds,6} мс");
        }
    }

    private void Try(string name, Action<By> wait)
    {
        var random = new Random(10);
        var button = Test("add-TEA-01");
        var success = 0;
        var waited = 0L;
        for (var i = 0; i < Runs; i++)
        {
            Slow(TimeSpan.FromMilliseconds(random.Next(100, 900)));
            Driver.Navigate().GoToUrl(Url);
            var clock = Stopwatch.StartNew();
            try
            {
                wait(button);
                Driver.FindElement(button).Click();
                success++;
            }
            catch (NoSuchElementException) { }                           // кнопки ще немає: невдача
            waited += clock.ElapsedMilliseconds;
        }
        output.WriteLine($"{name,-16}{success,3} із {Runs}   у середньому {waited / Runs,5} мс");
    }

    // Те саме, що список швидкостей на вкладці Network в інструментах розробника.
    private void Slow(TimeSpan latency) => ((ChromiumDriver)Driver).NetworkConditions =
        new ChromiumNetworkConditions { Latency = latency, DownloadThroughput = Fast, UploadThroughput = Fast };
}
