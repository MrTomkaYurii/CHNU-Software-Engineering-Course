using OpenTelemetry.Resources;
using OpenTelemetry.Trace;

// Навчальна заміна чужої служби чеків. Затримку змінюють під час роботи: POST /delay/8000.
var builder = WebApplication.CreateBuilder(args);
builder.Logging.SetMinimumLevel(LogLevel.Warning);
builder.Services.AddOpenTelemetry().ConfigureResource(r => r.AddService("receipts"))
    .WithTracing(t => t.AddAspNetCoreInstrumentation(o => o.Filter = c => c.Request.Path == "/receipts").AddOtlpExporter());
var app = builder.Build();
int delay = 80;
app.MapPost("/delay/{milliseconds:int}", (int milliseconds) => { delay = milliseconds; return $"затримка {delay} мс\n"; });
app.MapPost("/receipts", async (CancellationToken stop) => { await Task.Delay(delay, stop); return Results.Ok(new { receipt = Guid.NewGuid() }); });
app.Run();
