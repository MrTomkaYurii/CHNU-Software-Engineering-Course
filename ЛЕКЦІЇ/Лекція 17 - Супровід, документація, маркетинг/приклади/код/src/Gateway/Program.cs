// Посередник стоїть перед обома системами. Хто відповідає на яку адресу, вирішує routes.json, а не код.
var builder = WebApplication.CreateBuilder(args);
builder.Logging.SetMinimumLevel(LogLevel.Warning);
builder.Configuration.AddJsonFile(Path.GetFullPath(builder.Configuration["routes"] ?? "steps/0.json"), optional: false, reloadOnChange: true);
builder.Services.AddReverseProxy().LoadFromConfig(builder.Configuration.GetSection("ReverseProxy"));
var app = builder.Build();
app.MapReverseProxy();
app.Run();
