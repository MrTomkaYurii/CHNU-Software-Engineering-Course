using FluentValidation;
using Microsoft.AspNetCore.Authentication;
using Microsoft.EntityFrameworkCore;
using Orders.Api;
using Orders.Bll;
using Orders.Dal;

var builder = WebApplication.CreateBuilder(args);
var s = builder.Services;
s.AddControllers();
s.AddDbContext<OrdersDb>(o => o.UseSqlite(builder.Configuration.GetConnectionString("Orders") ?? "Data Source=orders.db"));
s.AddScoped<IOrderRepository, OrderRepository>();
s.AddScoped<ICatalog, Warehouse>();
s.AddScoped<IStock, Warehouse>();
s.AddScoped<OrderService>();
s.AddScoped<IQueryHandler<GetOrder, OrderView>, GetOrderHandler>();
s.AddSingleton<IValidator<NewOrder>, NewOrderValidator>();
s.AddSingleton<INumbers, RandomNumbers>();
s.AddSingleton<INotifier, LogNotifier>();
s.AddSingleton(TimeProvider.System);
s.AddHttpClient<IPaymentGateway, HttpPaymentGateway>(c =>
    c.BaseAddress = new Uri(builder.Configuration["Bank"] ?? "https://bank.invalid/"));
if (builder.Configuration.GetValue<bool>("Demo")) s.AddSingleton<IPaymentGateway, DemoBank>();   // показ без банку
s.AddAuthentication("ApiKey").AddScheme<AuthenticationSchemeOptions, ApiKeyHandler>("ApiKey", null);
s.AddAuthorization();

var app = builder.Build();
app.UseMiddleware<ExceptionHandlingMiddleware>();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
if (app.Configuration.GetValue<bool>("Demo")) await DemoBank.PrepareAsync(app.Services);
app.Run();

public partial class Program;                 // видимий для WebApplicationFactory
