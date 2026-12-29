namespace Library.UiTests;

/// <summary>Основа тестів: свій браузер кожному, докази після падіння.</summary>
public abstract class UiTest(LibraryServer server) : IDisposable
{
    protected IWebDriver Driver { get; } = Browser.Open();
    protected string Url { get; } = server.Url;

    public void Dispose()
    {
        try
        {
            if (TestContext.Current.TestState?.Result == TestResult.Failed)
                Evidence.Save(Driver);
        }
        finally
        {
            Driver.Quit();
        }
        GC.SuppressFinalize(this);
    }
}

