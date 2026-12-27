namespace Orders.UnitTests.Lessons;

/// <summary>Показує, коли xUnit створює і прибирає об'єкти. Запуск: перевірити.cmd життя.</summary>
public class SharedFixture : IDisposable
{
    public SharedFixture() => TestContext.Current.SendDiagnosticMessage("фікстура: створено");
    public int Uses;
    public void Dispose() => TestContext.Current.SendDiagnosticMessage($"фікстура: прибрано, використань {Uses}");
}

public class LifeCycle(SharedFixture shared) : IClassFixture<SharedFixture>
{
    private int counter;                                          // не спільне: новий об'єкт для кожного тесту

    [Fact] public void First() { shared.Uses++; Assert.Equal(1, ++counter); }
    [Fact] public void Second() { shared.Uses++; Assert.Equal(1, ++counter); }
}
