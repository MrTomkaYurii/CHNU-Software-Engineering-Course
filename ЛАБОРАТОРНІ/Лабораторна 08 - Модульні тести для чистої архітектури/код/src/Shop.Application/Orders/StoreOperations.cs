using FluentValidation;
using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>Перелік для касира: лише його магазин (НФВ-4).</summary>
public sealed record GetStoreOrdersQuery(int StoreId) : IRequest<IReadOnlyList<StoreOrderDto>>;

/// <summary>Коду видачі тут немає: його називає покупець.</summary>
public sealed record StoreOrderDto(string Number, string State, string RecipientName, int Quantity);

public sealed class GetStoreOrdersHandler(IOrderRepository orders)
    : IRequestHandler<GetStoreOrdersQuery, IReadOnlyList<StoreOrderDto>>
{
    public async Task<IReadOnlyList<StoreOrderDto>> Handle(GetStoreOrdersQuery query, CancellationToken ct) =>
        [.. (await orders.ActiveInStoreAsync(query.StoreId, ct)).Select(o =>
            new StoreOrderDto(o.Number, o.State.ToString(), o.Recipient.Name, o.Items.Sum(i => i.Quantity)))];
}

/// <summary>Касир зібрав замовлення.</summary>
public sealed record MarkReadyCommand(string OrderNumber, int StoreId) : IRequest;

public sealed class MarkReadyHandler(IOrderRepository orders, IUnitOfWork unitOfWork, INotifier notifier)
    : IRequestHandler<MarkReadyCommand>
{
    public async Task Handle(MarkReadyCommand command, CancellationToken ct)
    {
        var order = await orders.FindAsync(command.OrderNumber, ct);
        if (order is null || order.StoreId != command.StoreId)
            throw new NotFoundException("Замовлення", command.OrderNumber);
        if (order.State == OrderState.Ready)
            return;
        order.MarkReady();
        await unitOfWork.SaveChangesAsync(ct);
        await notifier.SendAsync(order.Recipient, $"Замовлення {order.Number} чекає на вас", ct);
    }
}

/// <summary>ВВ-4 «Видати замовлення». StoreId магазину касира беруть із його облікового запису.</summary>
public sealed record IssueOrderCommand(string OrderNumber, int StoreId, string Code) : IRequest<IssueOutcome>;

public sealed class IssueOrderValidator : AbstractValidator<IssueOrderCommand>
{
    public IssueOrderValidator()
    {
        RuleFor(c => c.OrderNumber).NotEmpty();
        RuleFor(c => c.StoreId).GreaterThan(0);
        RuleFor(c => c.Code).Matches(@"^[0-9]{4}\z").WithMessage("Код складається з чотирьох цифр");
    }
}

public sealed class IssueOrderHandler(IOrderRepository orders, IUnitOfWork unitOfWork, TimeProvider clock)
    : IRequestHandler<IssueOrderCommand, IssueOutcome>
{
    public async Task<IssueOutcome> Handle(IssueOrderCommand command, CancellationToken ct)
    {
        var order = await orders.FindAsync(command.OrderNumber, ct)
            ?? throw new NotFoundException("Замовлення", command.OrderNumber);
        var outcome = order.Issue(command.StoreId, command.Code, clock.GetUtcNow());
        if (outcome is IssueOutcome.Issued or IssueOutcome.WrongCode)          // змінилися лише ці два
            await unitOfWork.SaveChangesAsync(ct);
        return outcome;
    }
}
