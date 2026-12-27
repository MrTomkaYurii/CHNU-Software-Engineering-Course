namespace Step03;

using Common;

public class OrderManager
{
    private const decimal BigOrder = 10_000m, MediumOrder = 5_000m, BigRate = 0.10m, MediumRate = 0.05m;
    private const decimal TeaRate = 0.10m, FixedPromo = 100m, FixedPromoFrom = 1_000m;
    private const decimal CourierCost = 120m, FreeCourierFrom = 2_000m;
    private const decimal PostBase = 70m, PostFreeWeight = 2m, PostPerKg = 10m;

    private readonly Dictionary<string, Order> orders = [];
    public List<string> Outbox = [];
    private int lastNumber = 1;

    public string Place(OrderRequest request)
    {
        CheckContacts(request);
        List<OrderLine> lines = [.. request.Items.Select(i => new OrderLine(i.Sku, i.Quantity))];
        decimal subtotal = SubtotalOf(lines);
        decimal discount = DiscountOf(lines, subtotal, request.Promo);
        decimal deliveryCost = DeliveryCostOf(lines, request.Delivery, subtotal - discount);
        var o = new Order { Number = "З-" + lastNumber++, Customer = request.Customer, Delivery = request.Delivery, Lines = lines, Subtotal = subtotal, Discount = discount, DeliveryCost = deliveryCost, Total = subtotal - discount + deliveryCost };
        orders[o.Number] = o;
        Notify(o, "прийнято, " + PlaceText(o) + ", до сплати " + o.Total.ToString("0.00"));
        return o.Number;
    }

    private static void CheckContacts(OrderRequest request)
    {
        if (request.Items.Count == 0) throw new OrderException("порожній кошик");
        if (!request.Customer.HasValidPhone) throw new OrderException("телефон");
        if (request.Delivery != "store" && !request.Customer.Address.IsComplete) throw new OrderException("адреса");
    }

    private static decimal SubtotalOf(List<OrderLine> lines) => lines.Sum(l => Catalog.Items[l.Sku].Price * l.Quantity);
    private static decimal WeightOf(List<OrderLine> lines) => lines.Sum(l => Catalog.Items[l.Sku].Weight * l.Quantity);
    private static decimal TeaCostOf(List<OrderLine> lines) => lines.Where(l => Catalog.Items[l.Sku].Category == "чай").Sum(l => Catalog.Items[l.Sku].Price * l.Quantity);

    private static decimal DiscountOf(List<OrderLine> lines, decimal subtotal, string promo)
    {
        decimal volume = subtotal >= BigOrder ? subtotal * BigRate : subtotal >= MediumOrder ? subtotal * MediumRate : 0;
        decimal byPromo = promo switch
        {
            "" => 0,
            "TEA10" => TeaCostOf(lines) * TeaRate,
            "MINUS100" => subtotal >= FixedPromoFrom ? FixedPromo : 0,
            _ => throw new OrderException("промокод"),
        };
        return Math.Max(volume, byPromo);
    }

    private static decimal DeliveryCostOf(List<OrderLine> lines, string delivery, decimal toPay)
    {
        decimal weight = WeightOf(lines);
        return delivery switch
        {
            "store" => 0,
            "courier" => toPay >= FreeCourierFrom ? 0 : CourierCost,
            "post" => PostBase + (weight > PostFreeWeight ? Math.Ceiling(weight - PostFreeWeight) * PostPerKg : 0),
            _ => throw new OrderException("доставка"),
        };
    }

    private static string PlaceText(Order o) => o.Delivery switch
    {
        "store" => "чекає в магазині",
        "courier" => "кур'єр, " + o.Customer.Address,
        _ => "пошта, " + o.Customer.Address,
    };

    private void Notify(Order o, string text) => Outbox.Add(o.Customer.Phone + ": " + o.Customer.Name + ", замовлення " + o.Number + " " + text);

    public void ChangeStatus(string number, string action)
    {
        var o = orders[number];
        switch (action)
        {
            case "pay": Pay(o); break;
            case "send": Send(o); break;
            case "done": Finish(o); break;
            case "cancel": Cancel(o); break;
            default: throw new OrderException("дія");
        }
    }

    private void Pay(Order o)
    {
        if (o.Status != "new") throw new OrderException("не можна");
        o.Status = "paid";
        Notify(o, "оплачено");
    }

    private void Send(Order o)
    {
        if (o.Status != "paid" && !(o.Status == "new" && o.Delivery == "store")) throw new OrderException("не можна");
        o.Status = "sent";
        Notify(o, o.Delivery == "store" ? "можна забрати" : "у дорозі");
    }

    private static void Finish(Order o)
    {
        if (o.Status != "sent") throw new OrderException("не можна");
        o.Status = "done";
    }

    private void Cancel(Order o)
    {
        if (o.Status != "new" && o.Status != "paid") throw new OrderException("не можна");
        bool paid = o.Status == "paid";
        o.Status = "cancelled";
        Notify(o, paid ? "скасовано, повертаємо " + o.Total.ToString("0.00") : "скасовано");
    }

    public string Receipt(string number)
    {
        var o = orders[number];
        string r = "ЧЕК " + o.Number + "\n";
        foreach (var l in o.Lines) r += Catalog.Items[l.Sku].Name + " x" + l.Quantity + " = " + (Catalog.Items[l.Sku].Price * l.Quantity).ToString("0.00") + "\n";
        if (o.Discount > 0) r += "знижка " + o.Discount.ToString("0.00") + "\n";
        r += "доставка " + o.DeliveryCost.ToString("0.00") + "\n";
        r += "разом " + o.Total.ToString("0.00") + "\n";
        return r;
    }

    public string Waybill(string number)
    {
        var o = orders[number];
        string r = "НАКЛАДНА " + o.Number + "\n";
        foreach (var l in o.Lines) r += Catalog.Items[l.Sku].Name + " x" + l.Quantity + "\n";
        r += "вага " + WeightOf(o.Lines).ToString("0.00") + "\n";
        r += o.Delivery switch { "store" => "видати в магазині\n", "courier" => "кур'єр: " + o.Customer.Address + "\n", _ => "пошта: " + o.Customer.Address + "\n" };
        return r;
    }
}
