using FluentValidation;
using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Common;

namespace Shop.Application.Catalog;

/// <summary>ВВ-6, ФВ-10: менеджер змінює ціну, система пам'ятає попередню.</summary>
public sealed record ChangePriceCommand(string Sku, decimal NewPrice, string Manager) : IRequest;

public sealed class ChangePriceValidator : AbstractValidator<ChangePriceCommand>
{
    public ChangePriceValidator()
    {
        RuleFor(c => c.Sku).NotEmpty();
        RuleFor(c => c.Manager).NotEmpty();
        RuleFor(c => c.NewPrice).GreaterThan(0).PrecisionScale(18, 2, true).WithName("Ціна");   // ФВ-10.1
    }
}

public sealed class ChangePriceHandler(IProductRepository products, IUnitOfWork unitOfWork, TimeProvider clock)
    : IRequestHandler<ChangePriceCommand>
{
    public async Task Handle(ChangePriceCommand command, CancellationToken ct)
    {
        var product = await products.FindAsync(command.Sku, ct)
            ?? throw new NotFoundException("Товар", command.Sku);
        if (product.ChangePrice(new Money(command.NewPrice), command.Manager, clock.GetUtcNow()))
            await unitOfWork.SaveChangesAsync(ct);
    }
}
