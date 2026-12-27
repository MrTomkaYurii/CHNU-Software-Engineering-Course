using FluentValidation;
using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>ВВ-3 «Оплатити замовлення»: повідомлення банку про результат.</summary>
public sealed record ConfirmPaymentCommand(
    string OrderNumber, string OperationId, decimal Amount, bool Approved) : IRequest<PaymentOutcome>;

public sealed class ConfirmPaymentValidator : AbstractValidator<ConfirmPaymentCommand>
{
    public ConfirmPaymentValidator()
    {
        RuleFor(c => c.OrderNumber).NotEmpty();
        RuleFor(c => c.OperationId).NotEmpty();
        RuleFor(c => c.Amount).GreaterThan(0).PrecisionScale(18, 2, true);
    }
}

public sealed class ConfirmPaymentHandler(
    IOrderRepository orders, PickupCodes codes, IUnitOfWork unitOfWork,
    IPaymentGateway bank, INotifier notifier, TimeProvider clock)
    : IRequestHandler<ConfirmPaymentCommand, PaymentOutcome>
{
    public async Task<PaymentOutcome> Handle(ConfirmPaymentCommand command, CancellationToken ct)
    {
        var order = await orders.FindAsync(command.OrderNumber, ct)
            ?? throw new NotFoundException("Замовлення", command.OrderNumber);
        var payment = new Payment(command.OperationId, new Money(command.Amount), command.Approved);

        var outcome = order.RegisterPayment(payment);
        if (outcome == PaymentOutcome.Duplicate)
            return outcome;
        if (outcome == PaymentOutcome.Accepted)
            order.AssignCode(await codes.NextAsync(order.StoreId, ct));
        await unitOfWork.SaveChangesAsync(ct);

        switch (outcome)
        {
            case PaymentOutcome.Accepted:
                await notifier.SendAsync(order.Recipient,
                    $"Замовлення {order.Number} оплачено. Код видачі {order.PickupCode}", ct);
                break;
            case PaymentOutcome.RefundNeeded:
                await bank.RefundAsync(payment.OperationId, payment.Amount, ct);
                await notifier.SendAsync(order.Recipient,
                    $"Кошти за {order.Number} повертаємо на вашу картку", ct);
                break;
            case PaymentOutcome.Rejected when order.CanBePaid(clock.GetUtcNow()):
                await notifier.SendAsync(order.Recipient,
                    $"Банк відхилив оплату {order.Number}. Резерв ще діє, спробуйте іншу картку", ct);
                break;
        }
        return outcome;
    }
}
