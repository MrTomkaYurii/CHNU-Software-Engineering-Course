using FluentValidation;
using FluentValidation.Results;
using Microsoft.AspNetCore.Mvc;
using Shop.Api.Infrastructure;
using Shop.Application.Common;
using Shop.Domain.Common;

namespace Shop.Api.Tests;

public class ShopExceptionHandlerTests
{
    public static TheoryData<Exception, int> Known => new()
    {
        { new ValidationException([new ValidationFailure("Name", "порожнє")]), 400 },
        { new NotFoundException("Замовлення", "Z-0001"), 404 },
        { new DomainException("правило"), 409 },
        { new ConcurrencyException(), 409 },
    };

    [Theory]
    [MemberData(nameof(Known), DisableDiscoveryEnumeration = true)]
    public void ToProblem_KnownException_GivesStatus(Exception exception, int status) =>
        ShopExceptionHandler.ToProblem(exception)!.Status.Should().Be(status);

    [Fact]
    public void ToProblem_Validation_ListsFields()
    {
        var exception = new ValidationException(
            [new ValidationFailure("Name", "порожнє")]);

        var problem = ShopExceptionHandler.ToProblem(exception);

        problem.Should().BeOfType<ValidationProblemDetails>()
            .Which.Errors["Name"].Should().Equal("порожнє");
    }

    [Fact]
    public void ToProblem_UnknownException_IsLeftForStandardHandler() =>
        ShopExceptionHandler.ToProblem(new InvalidOperationException()).Should().BeNull();
}
