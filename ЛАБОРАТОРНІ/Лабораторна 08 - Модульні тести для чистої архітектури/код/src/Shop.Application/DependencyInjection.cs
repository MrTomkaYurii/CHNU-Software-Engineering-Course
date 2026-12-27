using System.Globalization;
using FluentValidation;
using MediatR;
using Microsoft.Extensions.DependencyInjection;
using Shop.Application.Common;
using Shop.Application.Orders;

namespace Shop.Application;

public static class DependencyInjection
{
    /// <summary>Реєструє обробники, валідатори й кроки конвеєра. Порядок кроків має значення.</summary>
    public static IServiceCollection AddApplication(this IServiceCollection services)
    {
        var assembly = typeof(DependencyInjection).Assembly;
        ValidatorOptions.Global.LanguageManager.Culture = new CultureInfo("uk");    // повідомлення українською
        services.AddMediatR(cfg => cfg.RegisterServicesFromAssembly(assembly));
        services.AddValidatorsFromAssembly(assembly);
        services.AddTransient(typeof(IPipelineBehavior<,>), typeof(SlowRequestBehavior<,>));
        services.AddTransient(typeof(IPipelineBehavior<,>), typeof(ValidationBehavior<,>));
        services.AddScoped<PickupCodes>();
        return services;
    }
}
