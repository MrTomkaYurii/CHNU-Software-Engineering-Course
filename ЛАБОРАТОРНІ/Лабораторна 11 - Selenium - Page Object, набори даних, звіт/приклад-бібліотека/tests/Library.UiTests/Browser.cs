using OpenQA.Selenium.Chrome;
using OpenQA.Selenium.Chromium;
using OpenQA.Selenium.Edge;
using OpenQA.Selenium.Firefox;

namespace Library.UiTests;

/// <summary>
/// Який браузер відкрити, вирішує змінна середовища, а не код тесту.
/// BROWSER: chrome (типово), firefox або edge. HEADED=1: показати вікно.
/// </summary>
public static class Browser
{
    public static string Name { get; } = Setting("BROWSER")?.ToLowerInvariant() ?? "chrome";
    public static bool Headed { get; } = Setting("HEADED") == "1";

    public static IWebDriver Open()
    {
        IWebDriver driver = Name switch
        {
            "chrome" => new ChromeDriver(Tuned(new ChromeOptions())),
            "edge" => new EdgeDriver(Tuned(new EdgeOptions())),
            "firefox" => new FirefoxDriver(Tuned(new FirefoxOptions())),
            _ => throw new InvalidOperationException(
                $"BROWSER={Name}: такого браузера тести не знають. Є chrome, firefox, edge")
        };
        driver.Manage().Timeouts().PageLoad = TimeSpan.FromSeconds(30);
        var facts = ((IHasCapabilities)driver).Capabilities;
        var window = Headed ? "з вікном" : "без вікна";
        Journal.Write($"Браузер: {Name} {facts.GetCapability("browserVersion")}, {window}");
        return driver;
    }

    // Chrome та Edge мають спільний рушій Chromium, тому й параметри в них однакові.
    private static T Tuned<T>(T options) where T : ChromiumOptions
    {
        if (!Headed) options.AddArgument("--headless=new");
        options.AddArgument("--window-size=1200,900");
        options.SetLoggingPreference(LogType.Browser, LogLevel.All);  // консоль сторінки
        return options;
    }

    private static FirefoxOptions Tuned(FirefoxOptions options)
    {
        if (!Headed) options.AddArgument("-headless");
        options.AddArguments("--width=1200", "--height=900");
        return options;
    }

    private static string? Setting(string name) =>
        Environment.GetEnvironmentVariable(name) is { Length: > 0 } value ? value : null;
}

