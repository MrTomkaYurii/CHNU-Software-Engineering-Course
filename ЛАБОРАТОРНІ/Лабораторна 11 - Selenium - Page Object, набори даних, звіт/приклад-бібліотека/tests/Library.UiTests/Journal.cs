namespace Library.UiTests;

/// <summary>Кроки тесту з часом. Рядки йдуть у вивід тесту, а звідти у звіт.</summary>
public static class Journal
{
    public static void Write(string what)
    {
        var line = $"{DateTime.Now:HH:mm:ss.fff}  {what}";
        TestContext.Current.TestOutputHelper?.WriteLine(line);
    }
}

