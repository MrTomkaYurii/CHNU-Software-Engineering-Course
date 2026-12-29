using OpenQA.Selenium.Chromium;

namespace Library.UiTests;

/// <summary>
/// Докази падіння: знімок екрана, розмітка, консоль браузера.
/// Лежать у TestResults/ui/{браузер}/{тест} біля файлу рішення.
/// </summary>
public static class Evidence
{
    private static readonly string Results = Path.Combine(Solution(), "TestResults", "ui");

    public static void Save(IWebDriver driver)
    {
        var name = FileName(TestContext.Current.Test!.TestDisplayName);
        var folder = Path.Combine(Results, Browser.Name, name);
        Directory.CreateDirectory(folder);

        Try(() => CloseDialog(driver));            // відкритий діалог не дасть зробити знімок
        Try(() => Journal.Write("Адреса: " + driver.Url));
        Try(() => ((ITakesScreenshot)driver).GetScreenshot()
            .SaveAsFile(Path.Combine(folder, "screenshot.png")));
        Try(() => driver.SwitchTo().DefaultContent());
        Try(() => File.WriteAllText(Path.Combine(folder, "page.html"), driver.PageSource));
        Try(() => SaveConsole(driver, Path.Combine(folder, "console.txt")));
        Journal.Write($"Докази: {Browser.Name}/{name}");
    }

    // Невдача з доказами не має заступити справжню причину падіння.
    private static void Try(Action save)
    {
        try { save(); }
        catch (Exception e) { Journal.Write("Не збережено: " + e.Message.Split('\n')[0]); }
    }

    private static void CloseDialog(IWebDriver driver)
    {
        try
        {
            var dialog = driver.SwitchTo().Alert();
            Journal.Write("На екрані діалог: " + dialog.Text);
            dialog.Dismiss();
        }
        catch (NoAlertPresentException) { }        // звичайний випадок: діалогу немає
    }

    private static void SaveConsole(IWebDriver driver, string file)
    {
        if (driver is ChromiumDriver)              // Firefox журналу консолі не віддає
            File.WriteAllLines(file, driver.Manage().Logs.GetLog(LogType.Browser)
                .Select(entry => entry.ToString()));
    }

    private static string FileName(string test)
    {
        var name = test.Replace("Library.UiTests.", "").Replace("(_: ", "(");
        foreach (var bad in "\"<>|:*?\\/\r\n")
            name = name.Replace(bad, '_');
        return name.Length > 100 ? name[..100] : name;
    }

    private static string Solution()
    {
        var folder = new DirectoryInfo(AppContext.BaseDirectory);
        while (folder is not null && !folder.EnumerateFiles("*.sln*").Any())
            folder = folder.Parent;
        return folder?.FullName ?? AppContext.BaseDirectory;
    }
}

