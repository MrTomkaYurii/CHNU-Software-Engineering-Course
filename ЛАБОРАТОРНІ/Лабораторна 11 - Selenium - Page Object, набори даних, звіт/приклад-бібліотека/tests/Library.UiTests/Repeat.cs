namespace Library.UiTests;

/// <summary>
/// Повторює тест стільки разів, скільки каже змінна REPEAT (типово один раз):
/// [Theory, MemberData(nameof(Repeat.Runs), MemberType = typeof(Repeat))]
/// </summary>
public static class Repeat
{
    public static IEnumerable<TheoryDataRow<int>> Runs =>
        Enumerable.Range(1, int.TryParse(Environment.GetEnvironmentVariable("REPEAT"), out var n) ? n : 1)
            .Select(run => new TheoryDataRow<int>(run));
}

