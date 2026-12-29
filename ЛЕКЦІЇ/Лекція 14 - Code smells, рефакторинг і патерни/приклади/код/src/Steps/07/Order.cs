namespace Step07;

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

    public string Name => Catalog.Items[Sku].Name;
    public decimal Cost => Catalog.Items[Sku].Price * Quantity;
    public decimal Weight => Catalog.Items[Sku].Weight * Quantity;
    public bool IsTea => Catalog.Items[Sku].Category == "чай";
}

public record OrderRequest(Customer Customer, string Delivery, IReadOnlyList<(string Sku, int Quantity)> Items, string Promo);

public class Order
{
    public required string Number; public required Customer Customer; public required IDelivery Delivery; public required List<OrderLine> Lines;
    public decimal Discount, DeliveryCost;

    public decimal Subtotal => Lines.Sum(l => l.Cost);
    public decimal TeaCost => Lines.Where(l => l.IsTea).Sum(l => l.Cost);
    public decimal Weight => Lines.Sum(l => l.Weight);
    public decimal ToPayForGoods => Subtotal - Discount;
    public decimal Total => ToPayForGoods + DeliveryCost;

    private OrderState state = new New();
    /// <summary>Подія: замовлення каже, що сталося, і не знає, хто слухає.</summary>
    public event Action<Order, string>? Changed;

    public void Accept() => Changed?.Invoke(this, "прийнято, " + Delivery.Promise(Customer.Address) + ", до сплати " + Total.ToString("0.00"));
    public void Pay() => state.Pay(this);
    public void Send() => state.Send(this);
    public void Finish() => state.Finish(this);
    public void Cancel() => state.Cancel(this);

    internal void Become(OrderState next, string? message = null)
    {
        state = next;
        if (message != null) Changed?.Invoke(this, message);
    }
}
