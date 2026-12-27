namespace Step07;

public class OrderManager
{
    private readonly Dictionary<string, Order> orders = [];
    public List<string> Outbox = [];
    private int lastNumber = 1;

    public string Place(OrderRequest request)
    {
        var delivery = Deliveries.Find(request.Delivery);
        CheckContacts(request, delivery);
        var o = new Order { Number = "З-" + lastNumber, Customer = request.Customer, Delivery = delivery!, Lines = [.. request.Items.Select(i => new OrderLine(i.Sku, i.Quantity))] };
        o.Discount = Discounts.With(request.Promo).For(o);
        if (delivery == null) throw new OrderException("доставка");
        o.DeliveryCost = delivery.CostFor(o);
        lastNumber++;
        orders[o.Number] = o;
        o.Changed += Notify;
        o.Accept();
        return o.Number;
    }

    private static void CheckContacts(OrderRequest request, IDelivery? delivery)
    {
        if (request.Items.Count == 0) throw new OrderException("порожній кошик");
        if (!request.Customer.HasValidPhone) throw new OrderException("телефон");
        if (delivery is not { NeedsAddress: false } && !request.Customer.Address.IsComplete) throw new OrderException("адреса");
    }

    private void Notify(Order o, string text) => Outbox.Add(o.Customer.Phone + ": " + o.Customer.Name + ", замовлення " + o.Number + " " + text);

    public void ChangeStatus(string number, string action)
    {
        var o = orders[number];
        switch (action)
        {
            case "pay": o.Pay(); break;
            case "send": o.Send(); break;
            case "done": o.Finish(); break;
            case "cancel": o.Cancel(); break;
            default: throw new OrderException("дія");
        }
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
