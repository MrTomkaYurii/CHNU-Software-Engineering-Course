using Library.Application;
using Library.Infrastructure;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

var database = builder.Configuration["Database:ConnectionString"]
    ?? "Data Source=library.db";
builder.Services.AddDbContext<LibraryDbContext>(options => options.UseSqlite(database));
builder.Services.AddScoped<ILoanRepository, LoanRepository>();
builder.Services.AddScoped<LoanService>();
builder.Services.AddSingleton(TimeProvider.System);
builder.Services.AddControllers();
builder.Services.AddOpenApi();
builder.Services.AddProblemDetails();

var app = builder.Build();

app.UseExceptionHandler();   // невідомий виняток → 500 без подробиць
app.UseDefaultFiles();       // «/» відкриває index.html
app.UseStaticFiles();        // роздає файли з wwwroot
app.MapControllers();
app.MapOpenApi();

using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<LibraryDbContext>();
    await db.Database.EnsureCreatedAsync();
}

app.Run();
