using MediatR;
using Shop.Application.Abstractions;
using Shop.Domain.Catalog;

namespace Shop.Application.Catalog;

/// <summary>ВВ-1: товари з ціною та наявністю в магазині (ФВ-1).</summary>
public sealed record GetCatalogQuery(int StoreId) : IRequest<IReadOnlyList<CatalogItemDto>>;

public sealed record CatalogItemDto(string Sku, string Name, decimal Price, string Availability);

public sealed class GetCatalogHandler(IProductRepository products, IStock stock)
    : IRequestHandler<GetCatalogQuery, IReadOnlyList<CatalogItemDto>>
{
    public async Task<IReadOnlyList<CatalogItemDto>> Handle(GetCatalogQuery query, CancellationToken ct)
    {
        var left = await stock.LeftAsync(query.StoreId, ct);
        return [.. (await products.ListAsync(ct)).Select(p => new CatalogItemDto(
            p.Sku, p.Name, p.Price.Amount,
            StockItem.AvailabilityOf(left.GetValueOrDefault(p.Sku)).ToString()))];
    }
}
