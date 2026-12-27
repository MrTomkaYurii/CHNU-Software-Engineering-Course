using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Shop.Application.Abstractions;
using Shop.Infrastructure.External;
using Shop.Infrastructure.Persistence;
using Shop.Infrastructure.Security;

namespace Shop.Infrastructure;

public static class DependencyInjection
{
    /// <summary>З'єднує порти з адаптерами. База обирається налаштуванням Database:Provider.</summary>
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration config)
    {
        services.AddDbContext<ShopDbContext>(options =>
        {
            var connection = config["Database:ConnectionString"];
            switch (config["Database:Provider"])
            {
                case "Postgres": options.UseNpgsql(connection, o => o.UseQuerySplittingBehavior(QuerySplittingBehavior.SplitQuery)); break;
                case null or "Sqlite": options.UseSqlite(connection ?? "Data Source=shop.db", o => o.UseQuerySplittingBehavior(QuerySplittingBehavior.SplitQuery)); break;
                case var other: throw new InvalidOperationException($"Невідома база: {other}");
            }
        });
        services.Configure<JwtOptions>(config.GetSection(JwtOptions.Section));

        services.AddScoped<IUnitOfWork>(sp => sp.GetRequiredService<ShopDbContext>());
        services.AddScoped<IOrderRepository, OrderRepository>();
        services.AddScoped<IProductRepository, ProductRepository>();
        services.AddScoped<IEmployeeRepository, EmployeeRepository>();
        services.AddScoped<IStock, StockStore>();
        services.AddSingleton<IPaymentGateway, SimulatedBank>();
        services.AddSingleton<INotifier, LogNotifier>();
        services.AddSingleton<IPickupCodeSource, RandomCodeSource>();
        services.AddSingleton<IPasswordHasher, Pbkdf2PasswordHasher>();
        services.AddSingleton<ITokenIssuer, JwtTokenIssuer>();
        services.AddSingleton(TimeProvider.System);
        return services;
    }
}
