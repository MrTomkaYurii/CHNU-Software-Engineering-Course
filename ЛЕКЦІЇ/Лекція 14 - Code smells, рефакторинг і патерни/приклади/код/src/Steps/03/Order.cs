namespace Step03;

using Common;

public class OrderException(string reason) : Exception("ПОМИЛКА: " + reason);

public record Address(string City, string Street, string House)
{
    public bool IsComplete => City != "" && Street != "" && House != "";
    public override string ToString() => City + ", " + Street + ", " + House;
}

public record Customer(string Name, string Phone, Address Address)
{
    public bool HasValidPhone => Phone.StartsWith("+380") && Phone.Length == 13;
}

/// <summary>Рядок замовлення. Після створення завжди правильний, тому далі його не перевіряють.</summary>
public record OrderLine
{
    private const int MaxQuantity = 99;
    public string Sku { get; }
    public int Quantity { get; }

    public OrderLine(string sku, int quantity)
    {
        if (!Catalog.Items.ContainsKey(sku)) throw new OrderException("немає товару " + sku);
        if (quantity < 1 || quantity > MaxQuantity) throw new OrderException("кількість");
        Sku = sku; Quantity = quantity;
    }
}

public record OrderRequest(Customer Customer, string Delivery, IReadOnlyList<(string Sku, int Quantity)> Items, string Promo);

public class Order
{
    public required string Number; public required Customer Customer; public required string Delivery; public required List<OrderLine> Lines;
    public string Status = "new";
    public decimal Subtotal, Discount, DeliveryCost, Total;
}
