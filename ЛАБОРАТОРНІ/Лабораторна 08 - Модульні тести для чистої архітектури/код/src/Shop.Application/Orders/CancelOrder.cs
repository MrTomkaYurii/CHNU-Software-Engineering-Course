using FluentValidation;
using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>ФВ-7.1: скасовує покупець. Телефон доводить, що замовлення його.</summary>
public sealed record CancelOrderCommand(string OrderNumber, string Phone) : IRequest<CancelOutcome>;

public sealed class CancelOrderValidator : AbstractValidator<CancelOrderCommand>
{
    public CancelOrderValidator()
    {
        RuleFor(c => c.OrderNumber).NotEmpty();
        RuleFor(c => c.Phone).Must(p => PhoneNumber.TryParse(p, out _))
            .WithMessage("Номер телефону має вигляд +380XXXXXXXXX");
    }
}

public sealed class CancelOrderHandler(
    IOrderRepository orders, IStock stock, IUnitOfWork unitOfWork,
    IPaymentGateway bank, INotifier notifier)
    : IRequestHandler<CancelOrderCommand, CancelOutcome>
{
    public async Task<CancelOutcome> Handle(CancelOrderCommand command, CancellationToken ct)
    {
        var order = await orders.FindAsync(command.OrderNumber, ct);
        if (order is null || order.Recipient.Phone != PhoneNumber.Parse(command.Phone))
            throw new NotFoundException("Замовлення", command.OrderNumber);

        var result = order.Cancel();
        if (result.Outcome != CancelOutcome.Cancelled)
            return result.Outcome;

        await stock.ReleaseAsync(order.Number, ct);
        await unitOfWork.SaveChangesAsync(ct);

        if (result.Refund is { } payment)
            await bank.RefundAsync(payment.OperationId, payment.Amount, ct);
        await notifier.SendAsync(order.Recipient, $"Замовлення {order.Number} скасовано", ct);
        return result.Outcome;
    }
}
