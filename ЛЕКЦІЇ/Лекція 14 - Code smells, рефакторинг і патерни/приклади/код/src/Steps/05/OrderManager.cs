namespace Step05;

public class OrderManager
{
    private const decimal BigOrder = 10_000m, MediumOrder = 5_000m, BigRate = 0.10m, MediumRate = 0.05m;
    private const decimal TeaRate = 0.10m, FixedPromo = 100m, FixedPromoFrom = 1_000m;

    private readonly Dictionary<string, Order> orders = [];
    public List<string> Outbox = [];
    private int lastNumber = 1;

    public string Place(OrderRequest request)
    {
        var delivery = Deliveries.Find(request.Delivery);
        CheckContacts(request, delivery);
        var o = new Order { Number = "З-" + lastNumber, Customer = request.Customer, Delivery = delivery!, Lines = [.. request.Items.Select(i => new OrderLine(i.Sku, i.Quantity))] };
        o.Discount = DiscountOf(o, request.Promo);
        if (delivery == null) throw new OrderException("доставка");
        o.DeliveryCost = delivery.CostFor(o);
        lastNumber++;
        orders[o.Number] = o;
        Notify(o, "прийнято, " + o.Delivery.Promise(o.Customer.Address) + ", до сплати " + o.Total.ToString("0.00"));
        return o.Number;
    }

    private static void CheckContacts(OrderRequest request, IDelivery? delivery)
    {
        if (request.Items.Count == 0) throw new OrderException("порожній кошик");
        if (!request.Customer.HasValidPhone) throw new OrderException("телефон");
        if (delivery is not { NeedsAddress: false } && !request.Customer.Address.IsComplete) throw new OrderException("адреса");
    }

    private static decimal DiscountOf(Order o, string promo)
    {
        decimal volume = o.Subtotal >= BigOrder ? o.Subtotal * BigRate : o.Subtotal >= MediumOrder ? o.Subtotal * MediumRate : 0;
        decimal byPromo = promo switch
        {
            "" => 0,
            "TEA10" => o.TeaCost * TeaRate,
            "MINUS100" => o.Subtotal >= FixedPromoFrom ? FixedPromo : 0,
            _ => throw new OrderException("промокод"),
        };
        return Math.Max(volume, byPromo);
    }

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
        if (o.Status != "paid" && !(o.Status == "new" && o.Delivery.CanSendUnpaid)) throw new OrderException("не можна");
        o.Status = "sent";
        Notify(o, o.Delivery.Dispatched);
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
        foreach (var l in o.Lines) r += l.Name + " x" + l.Quantity + " = " + l.Cost.ToString("0.00") + "\n";
        if (o.Discount > 0) r += "знижка " + o.Discount.ToString("0.00") + "\n";
        r += "доставка " + o.DeliveryCost.ToString("0.00") + "\n";
        r += "разом " + o.Total.ToString("0.00") + "\n";
        return r;
    }

    public string Waybill(string number)
    {
        var o = orders[number];
        string r = "НАКЛАДНА " + o.Number + "\n";
        foreach (var l in o.Lines) r += l.Name + " x" + l.Quantity + "\n";
        r += "вага " + o.Weight.ToString("0.00") + "\n";
        r += o.Delivery.WaybillLine(o.Customer.Address) + "\n";
        return r;
    }
}
