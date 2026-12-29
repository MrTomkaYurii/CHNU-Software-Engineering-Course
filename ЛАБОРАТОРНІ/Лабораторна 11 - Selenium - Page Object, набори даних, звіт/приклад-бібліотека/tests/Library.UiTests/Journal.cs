namespace Library.UiTests;

/// <summary>Кроки тесту з часом. Рядки потрапляють у вивід тесту, а звідти у звіт.</summary>
public static class Journal
{
    public static void Write(string what) =>
        TestContext.Current.TestOutputHelper?.WriteLine($"{DateTime.Now:HH:mm:ss.fff}  {what}");
}

