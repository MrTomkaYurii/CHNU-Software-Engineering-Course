using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Playwright;
using static Microsoft.Playwright.Assertions;

namespace Shop.PlaywrightTests;

/// <summary>Один сервер і один браузер на всі тести; кожен тест отримує власний контекст, тобто чистий профіль.</summary>
public class BrowserFixture : IAsyncLifetime
{
    private WebApplication app = null!;
    private IPlaywright playwright = null!;
    public IBrowser Browser { get; private set; } = null!;
    public string Url { get; private set; } = "";

    public async ValueTask InitializeAsync()
    {
        app = Site.Build(["--urls=http://127.0.0.1:0", "--Logging:LogLevel:Default=Warning"]);
        await app.StartAsync();
        Url = app.Services.GetRequiredService<IServer>().Features.Get<IServerAddressesFeature>()!.Addresses.First();
        playwright = await Playwright.CreateAsync();
        Browser = await playwright.Chromium.LaunchAsync(new() { Channel = "chrome" });   // беремо встановлений Chrome
    }

    public async ValueTask DisposeAsync()
    {
        await Browser.DisposeAsync();
        playwright.Dispose();
        await app.DisposeAsync();
    }
}

public class OrderTests(BrowserFixture fixture) : IClassFixture<BrowserFixture>, IAsyncLifetime
{
    private IBrowserContext context = null!;
    private IPage page = null!;

    public async ValueTask InitializeAsync()
    {
        context = await fixture.Browser.NewContextAsync(new() { BaseURL = fixture.Url });
        await context.Tracing.StartAsync(new() { Screenshots = true, Snapshots = true, Sources = true });
        page = await context.NewPageAsync();
    }

    public async ValueTask DisposeAsync()
    {
        var trace = Path.Combine(Path.GetTempPath(), "tspp-lecture13", "traces", TestContext.Current.TestMethod!.MethodName + ".zip");
        await context.Tracing.StopAsync(new() { Path = trace });
        await context.DisposeAsync();
    }

    [Fact]
    public async Task Order_PayByCard_AcceptedAfterBank()
    {
        await page.GotoAsync("/");
        // Без Exact під назву підпадає ще й «Додати Чайник», і Playwright відмовляється вгадувати
        await page.GetByRole(AriaRole.Button, new() { Name = "Додати Чай", Exact = true }).ClickAsync();
        await Expect(page.GetByTestId("cart-count")).ToHaveTextAsync("1");

        await page.GetByTestId("cart-link").ClickAsync();
        await page.GetByLabel("Телефон").FillAsync("+380501234567");
        await page.GetByLabel("Пункт видачі").SelectOptionAsync("Чернівці, Головна 45");
        await page.GetByLabel("Карткою зараз").CheckAsync();
        await page.GetByRole(AriaRole.Button, new() { Name = "Оформити" }).ClickAsync();

        var bank = page.FrameLocator("iframe[name=bank]");
        await bank.GetByLabel("Код із SMS").FillAsync("0000");
        await bank.GetByRole(AriaRole.Button, new() { Name = "Сплатити" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Status)).ToContainTextAsync("прийнято");
    }

    [Fact]
    public async Task Login_RightPassword_ShowsEmail()
    {
        await page.GotoAsync("/login");
        await page.GetByLabel("Пошта").FillAsync("olena@example.com");
        await page.GetByLabel("Пароль").FillAsync("correct-horse");
        await page.GetByRole(AriaRole.Button, new() { Name = "Увійти" }).ClickAsync();
        await Expect(page.GetByTestId("user")).ToHaveTextAsync("olena@example.com");
        await Expect(page.Locator("[data-testid^=product-]")).ToHaveCountAsync(5);
    }

    /// <summary>Мережу можна підмінити просто в браузері: сервер про це не знає.</summary>
    [Fact]
    public async Task Catalog_EmptyAnswer_ShowsNoCards()
    {
        await page.RouteAsync("**/api/products*", r => r.FulfillAsync(new() { Json = Array.Empty<object>() }));
        await page.GotoAsync("/");
        await Expect(page.GetByTestId("spinner")).ToHaveCountAsync(0);
        await Expect(page.Locator("article")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task NewContext_Cost()
    {
        var clock = System.Diagnostics.Stopwatch.StartNew();
        for (int i = 0; i < 5; i++)
        {
            await using var c = await fixture.Browser.NewContextAsync();
            await (await c.NewPageAsync()).GotoAsync(fixture.Url + "/help");
        }
        TestContext.Current.TestOutputHelper!.WriteLine($"Новий контекст, сторінка, закриття: {clock.ElapsedMilliseconds / 5} мс");
    }

    [Fact]
    public async Task SlowCatalog_TwentyRuns_NoExplicitWaits()
    {
        var clock = System.Diagnostics.Stopwatch.StartNew();
        for (int i = 0; i < 20; i++)
        {
            await page.GotoAsync("/?delay=100-1500");
            await page.GetByTestId("add-TEA").ClickAsync();
        }
        TestContext.Current.TestOutputHelper!.WriteLine($"Playwright: 20 з 20, у середньому {clock.ElapsedMilliseconds / 20} мс разом із відкриттям сторінки");
    }
}
