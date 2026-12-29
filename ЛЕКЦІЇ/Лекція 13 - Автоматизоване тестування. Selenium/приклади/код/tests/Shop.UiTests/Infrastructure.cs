using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;
using Microsoft.Extensions.DependencyInjection;
using OpenQA.Selenium.Chromium;
using OpenQA.Selenium.Chrome;
using OpenQA.Selenium.Edge;
using OpenQA.Selenium.Remote;

[assembly: AssemblyFixture(typeof(Shop.UiTests.ShopServer))]

namespace Shop.UiTests;

/// <summary>Один сервер на всі тести, на вільному порту.</summary>
public class ShopServer : IAsyncLifetime
{
    private WebApplication app = null!;
    public string Url { get; private set; } = "";

    public async ValueTask InitializeAsync()
    {
        app = Site.Build(["--urls=http://127.0.0.1:0", "--Logging:LogLevel:Default=Warning"]);
        await app.StartAsync();
        Url = app.Services.GetRequiredService<IServer>().Features.Get<IServerAddressesFeature>()!.Addresses.First();
    }

    public async ValueTask DisposeAsync() => await app.DisposeAsync();
}

/// <summary>Браузер вибирають змінними середовища: BROWSER=edge, HEADED=1, GRID=http://localhost:4444.</summary>
public static class Browser
{
    public static IWebDriver Open(int width = 1200, int height = 900)
    {
        bool edge = Environment.GetEnvironmentVariable("BROWSER") == "edge";
        ChromiumOptions options = edge ? new EdgeOptions() : new ChromeOptions();
        if (Environment.GetEnvironmentVariable("HEADED") is null) options.AddArgument("--headless=new");
        options.AddArgument($"--window-size={width},{height}");
        if (Environment.GetEnvironmentVariable("GRID") is { } grid)
            return new RemoteWebDriver(new Uri(grid), options) { FileDetector = new LocalFileDetector() };   // файл поїде на вузол
        return edge ? new EdgeDriver((EdgeOptions)options) : new ChromeDriver((ChromeOptions)options);
    }
}

/// <summary>Готує стан без інтерфейсу: швидко й без зайвих причин упасти.</summary>
public class ShopApi : IDisposable
{
    private readonly HttpClient http;
    public string Sid { get; } = Guid.NewGuid().ToString("N");

    public ShopApi(string url)
    {
        var cookies = new CookieContainer();
        cookies.Add(new Uri(url), new System.Net.Cookie("sid", Sid));
        http = new HttpClient(new HttpClientHandler { CookieContainer = cookies }) { BaseAddress = new Uri(url) };
    }

    public async Task PutInCart(string sku, int quantity) =>
        (await http.PostAsJsonAsync("/api/cart", new Line(sku, quantity))).EnsureSuccessStatusCode();

    public async Task<string> PlaceOrder(string phone = "+380501234567")
    {
        var response = await http.PostAsJsonAsync("/api/orders", new NewOrder(phone, 1, "cash", false));
        return (await response.EnsureSuccessStatusCode().Content.ReadFromJsonAsync<PlacedOrder>())!.Number;
    }

    public void Dispose() => http.Dispose();
}

/// <summary>Основа тестів інтерфейсу: свій браузер, свій відвідувач, знімок у разі падіння.</summary>
public abstract class UiTest : IDisposable
{
    protected readonly IWebDriver Driver;
    protected readonly ShopApi Api;
    protected readonly string Url;

    protected UiTest(ShopServer server)
    {
        Url = server.Url;
        Api = new ShopApi(Url);
        Driver = Browser.Open();
        Driver.Navigate().GoToUrl(Url + "/help");                          // cookie можна дати лише сторінці того самого сайту
        Driver.Manage().Cookies.DeleteAllCookies();
        Driver.Manage().Cookies.AddCookie(new OpenQA.Selenium.Cookie("sid", Api.Sid));
    }

    public void Dispose()
    {
        try
        {
            if (TestContext.Current.TestState?.Result == TestResult.Failed) SaveEvidence();
        }
        finally { Driver.Quit(); Api.Dispose(); GC.SuppressFinalize(this); }
    }

    private void SaveEvidence()
    {
        var folder = Path.Combine(Path.GetTempPath(), "tspp-lecture13", "failures");
        Directory.CreateDirectory(folder);
        var name = Path.Combine(folder, TestContext.Current.Test!.TestDisplayName.Split('(')[0]);
        ((ITakesScreenshot)Driver).GetScreenshot().SaveAsFile(name + ".png");
        File.WriteAllText(name + ".html", Driver.PageSource);
        TestContext.Current.TestOutputHelper!.WriteLine($"Знімок: {name}.png, адреса: {Driver.Url}");
    }
}
