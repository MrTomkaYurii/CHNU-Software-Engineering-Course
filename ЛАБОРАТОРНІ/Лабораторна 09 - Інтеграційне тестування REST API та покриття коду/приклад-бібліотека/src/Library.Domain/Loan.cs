namespace Library.Domain;

public sealed class Loan
{
    private Loan() { }                                         // для Entity Framework

    public Guid Id { get; private init; }
    public string Book { get; private init; } = "";
    public DateTimeOffset DueAt { get; private init; }

    public static Loan Start(string book, DateTimeOffset now) =>
        new() { Id = Guid.NewGuid(), Book = book, DueAt = now.AddDays(14) };
}
