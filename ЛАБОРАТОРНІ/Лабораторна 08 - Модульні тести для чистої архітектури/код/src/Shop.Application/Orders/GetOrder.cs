using MediatR;
using Shop.Application.Abstractions;
using Shop.Application.Common;
using Shop.Domain.Orders;

namespace Shop.Application.Orders;

/// <summary>ФВ-7: покупець бачить своє замовлення. Чуже й неіснуюче для нього однакові.</summary>
public sealed record GetOrderQuery(string OrderNumber, string? Phone) : IRequest<OrderDto>;

public sealed class GetOrderHandler(IOrderRepository orders) : IRequestHandler<GetOrderQuery, OrderDto>
{
    public async Task<OrderDto> Handle(GetOrderQuery query, CancellationToken ct)
    {
        var order = await orders.FindAsync(query.OrderNumber, ct);
        if (order is null || !PhoneNumber.TryParse(query.Phone, out var phone) || order.Recipient.Phone != phone)
            throw new NotFoundException("Замовлення", query.OrderNumber);
        return order.ToDto();
    }
}
