namespace Library.UiTests;

/// <summary>
/// Повторює тест стільки разів, скільки каже змінна REPEAT (типово один раз):
/// [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
/// </summary>
public static class Repeat
{
    public static IEnumerable<TheoryDataRow<int>> Runs =>
        Enumerable.Range(1, Times()).Select(run => new TheoryDataRow<int>(run));

    private static int Times()
    {
        var repeat = Environment.GetEnvironmentVariable("REPEAT");
        return int.TryParse(repeat, out var times) ? times : 1;
    }
}

