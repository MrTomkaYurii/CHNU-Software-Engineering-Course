using Npgsql;

// Найменший вебзастосунок, який можна запакувати: дві проби здоров'я, одна команда, один запит, PostgreSQL.
// Замініть «нотатки» на команду й запит вашої теми з частини Б лабораторної 8.
var builder = WebApplication.CreateBuilder(args);
var connection = builder.Configuration["Database:ConnectionString"]
    ?? throw new InvalidOperationException("Задайте змінну середовища Database__ConnectionString");
builder.Services.AddNpgsqlDataSource(connection);
var app = builder.Build();
var db = app.Services.GetRequiredService<NpgsqlDataSource>();

await using (var create = db.CreateCommand(
    "create table if not exists notes (id int generated always as identity primary key, text varchar(200) not null)"))
    await create.ExecuteNonQueryAsync();

// Живий: процес відповідає. Готовий: ще й база доступна.
app.MapGet("/health/live", () => "Healthy");
app.MapGet("/health/ready", async (CancellationToken ct) =>
{
    try
    {
        await using var ping = db.CreateCommand("select 1");
        await ping.ExecuteScalarAsync(ct);
        return Results.Text("Healthy");
    }
    catch (NpgsqlException)
    {
        return Results.Text("Unhealthy", statusCode: 503);
    }
});

// Команда
app.MapPost("/api/notes", async (NewNote note, CancellationToken ct) =>
{
    if (string.IsNullOrWhiteSpace(note.Text) || note.Text.Length > 200)
        return Results.Problem("Текст має від 1 до 200 символів", statusCode: 400);
    await using var insert = db.CreateCommand("insert into notes (text) values ($1) returning id");
    insert.Parameters.AddWithValue(note.Text);
    var id = (int)(await insert.ExecuteScalarAsync(ct))!;
    return Results.Created($"/api/notes/{id}", new Note(id, note.Text));
});

// Запит
app.MapGet("/api/notes", async (CancellationToken ct) =>
{
    await using var select = db.CreateCommand("select id, text from notes order by id");
    await using var reader = await select.ExecuteReaderAsync(ct);
    var notes = new List<Note>();
    while (await reader.ReadAsync(ct))
        notes.Add(new Note(reader.GetInt32(0), reader.GetString(1)));
    return notes;
});

app.Run();

record NewNote(string Text);
record Note(int Id, string Text);
