using System.Reflection;
using MediatR;
using Microsoft.AspNetCore.Mvc;
using NetArchTest.Rules;
using Shop.Domain.Orders;

namespace Shop.ArchitectureTests;

/// <summary>Правило залежностей: стрілки в коді дивляться лише всередину.</summary>
public class LayerTests
{
    private static readonly Assembly Domain = typeof(Order).Assembly;
    private static readonly Assembly Application =
        typeof(Shop.Application.DependencyInjection).Assembly;
    private static readonly Assembly Infrastructure =
        typeof(Shop.Infrastructure.DependencyInjection).Assembly;
    private static readonly Assembly Api =
        typeof(Shop.Api.Controllers.OrdersController).Assembly;

    [Fact]
    public void Domain_DependsOnNothingButDotNet() =>
        Domain.GetReferencedAssemblies().Select(a => a.Name)
            .Where(name => name != "netstandard")      // його додає сам Coverlet
            .Should().OnlyContain(name => name!.StartsWith("System"));

    [Fact]
    public void Application_DoesNotKnowOuterLayers() =>
        Check(Types.InAssembly(Application).ShouldNot().HaveDependencyOnAny(
            "Shop.Infrastructure", "Shop.Api",
            "Microsoft.EntityFrameworkCore", "Microsoft.AspNetCore"));

    [Fact]
    public void Infrastructure_DoesNotKnowApi() =>
        Check(Types.InAssembly(Infrastructure)
            .ShouldNot().HaveDependencyOnAny("Shop.Api"));

    [Fact]
    public void Controllers_DoNotTouchDatabase() =>
        Check(Types.InAssembly(Api).That().Inherit(typeof(ControllerBase))
            .ShouldNot().HaveDependencyOnAny(
                "Shop.Infrastructure.Persistence", "Microsoft.EntityFrameworkCore"));

    [Fact]
    public void Handlers_AreSealedAndNamedByConvention() =>
        Check(Types.InAssembly(Application)
            .That().ImplementInterface(typeof(IRequestHandler<,>))
            .Or().ImplementInterface(typeof(IRequestHandler<>))
            .Should().BeSealed().And().HaveNameEndingWith("Handler"));

    [Fact]
    public void Entities_HaveNoPublicSetters() =>
        Domain.GetExportedTypes().SelectMany(t => t.GetProperties())
            .Where(p => p.DeclaringType!.Assembly == Domain)
            .Where(p => p.SetMethod is { IsPublic: true } && !IsInitOnly(p))
            .Select(p => $"{p.DeclaringType!.Name}.{p.Name}")
            .Should().BeEmpty();

    private static bool IsInitOnly(PropertyInfo p) =>
        p.SetMethod!.ReturnParameter.GetRequiredCustomModifiers()
            .Any(m => m.FullName == "System.Runtime.CompilerServices.IsExternalInit");

    private static void Check(ConditionList rule)
    {
        var result = rule.GetResult();
        result.IsSuccessful.Should().BeTrue("порушують: {0}",
            string.Join(", ", result.FailingTypes?.Select(t => t.FullName) ?? []));
    }
}
