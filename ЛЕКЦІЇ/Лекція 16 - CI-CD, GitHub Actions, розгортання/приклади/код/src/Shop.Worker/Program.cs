using Shop.Core;

var builder = WebApplication.CreateBuilder(args);
var database = new Database(builder.Configuration.GetConnectionString("Shop")!);
var broker = new Broker(builder.Configuration["Broker:Url"]!);

var app = builder.Build();
app.MapGet("/health/live", () => "живий");

while (!await broker.IsAliveAsync())
{
    app.Logger.LogWarning("Брокер ще не відповідає");
    await Task.Delay(2000);
}

await broker.ConsumeAsync(async id =>
{
    await Task.Delay(500);      // наче збираємо замовлення на складі
    await database.SetStatusAsync(id, "зібрано");
    app.Logger.LogInformation("Замовлення {Id} зібрано на {Host}", id, Environment.MachineName);
});
app.Run();
