namespace Step02;

using Common;

public class OrderException(string reason) : Exception("ПОМИЛКА: " + reason);

public class Order
{
    public string Number = "", CustomerName = "", Phone = "", City = "", Street = "", House = "", Delivery = "", Status = "new";
    public List<string> Items = [];
    public decimal Subtotal, Discount, DeliveryCost, Total;
}

public class OrderManager
{
    private const int MaxQuantity = 99;
    private const decimal BigOrder = 10_000m, MediumOrder = 5_000m, BigRate = 0.10m, MediumRate = 0.05m;
    private const decimal TeaRate = 0.10m, FixedPromo = 100m, FixedPromoFrom = 1_000m;
    private const decimal CourierCost = 120m, FreeCourierFrom = 2_000m;
    private const decimal PostBase = 70m, PostFreeWeight = 2m, PostPerKg = 10m;

    private readonly Dictionary<string, Order> orders = [];
    public List<string> Outbox = [];
    private int lastNumber = 1;

    public string Place(string name, string phone, string city, string street, string house, string delivery, List<string> items, string promo)
    {
        CheckContacts(items, phone, city, street, house, delivery);
        decimal subtotal = SubtotalOf(items);
        decimal discount = DiscountOf(items, subtotal, promo);
        decimal deliveryCost = DeliveryCostOf(items, delivery, subtotal - discount);
        var o = new Order { Number = "З-" + lastNumber++, CustomerName = name, Phone = phone, City = city, Street = street, House = house, Delivery = delivery, Items = items, Subtotal = subtotal, Discount = discount, DeliveryCost = deliveryCost, Total = subtotal - discount + deliveryCost };
        orders[o.Number] = o;
        Notify(o, "прийнято, " + PlaceText(o) + ", до сплати " + o.Total.ToString("0.00"));
        return o.Number;
    }

    private static void CheckContacts(List<string> items, string phone, string city, string street, string house, string delivery)
    {
        if (items.Count == 0) throw new OrderException("порожній кошик");
        if (!phone.StartsWith("+380") || phone.Length != 13) throw new OrderException("телефон");
        if (delivery != "store" && (city == "" || street == "" || house == "")) throw new OrderException("адреса");
    }

    private static decimal SubtotalOf(List<string> items)
    {
        decimal subtotal = 0;
        foreach (var i in items)
        {
            var p = i.Split(';');
            if (!Catalog.Items.ContainsKey(p[0])) throw new OrderException("немає товару " + p[0]);
            int quantity = int.Parse(p[1]);
            if (quantity < 1 || quantity > MaxQuantity) throw new OrderException("кількість");
            subtotal += Catalog.Items[p[0]].Price * quantity;
        }
        return subtotal;
    }

    private static decimal WeightOf(List<string> items)
    {
        decimal weight = 0;
        foreach (var i in items) { var p = i.Split(';'); weight += Catalog.Items[p[0]].Weight * int.Parse(p[1]); }
        return weight;
    }

    private static decimal TeaCostOf(List<string> items)
    {
        decimal cost = 0;
        foreach (var i in items) { var p = i.Split(';'); var c = Catalog.Items[p[0]]; if (c.Category == "чай") cost += c.Price * int.Parse(p[1]); }
        return cost;
    }

    private static decimal DiscountOf(List<string> items, decimal subtotal, string promo)
    {
        decimal volume = subtotal >= BigOrder ? subtotal * BigRate : subtotal >= MediumOrder ? subtotal * MediumRate : 0;
        decimal byPromo = promo switch
        {
            "" => 0,
            "TEA10" => TeaCostOf(items) * TeaRate,
            "MINUS100" => subtotal >= FixedPromoFrom ? FixedPromo : 0,
            _ => throw new OrderException("промокод"),
        };
        return Math.Max(volume, byPromo);
    }

    private static decimal DeliveryCostOf(List<string> items, string delivery, decimal toPay)
    {
        decimal weight = WeightOf(items);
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
        "courier" => "кур'єр, " + AddressOf(o),
        _ => "пошта, " + AddressOf(o),
    };

    private static string AddressOf(Order o) => o.City + ", " + o.Street + ", " + o.House;

    private void Notify(Order o, string text) => Outbox.Add(o.Phone + ": " + o.CustomerName + ", замовлення " + o.Number + " " + text);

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
        foreach (var i in o.Items) { var p = i.Split(';'); var c = Catalog.Items[p[0]]; r += c.Name + " x" + p[1] + " = " + (c.Price * int.Parse(p[1])).ToString("0.00") + "\n"; }
        if (o.Discount > 0) r += "знижка " + o.Discount.ToString("0.00") + "\n";
        r += "доставка " + o.DeliveryCost.ToString("0.00") + "\n";
        r += "разом " + o.Total.ToString("0.00") + "\n";
        return r;
    }

    public string Waybill(string number)
    {
        var o = orders[number];
        string r = "НАКЛАДНА " + o.Number + "\n";
        foreach (var i in o.Items) { var p = i.Split(';'); r += Catalog.Items[p[0]].Name + " x" + p[1] + "\n"; }
        r += "вага " + WeightOf(o.Items).ToString("0.00") + "\n";
        r += o.Delivery switch { "store" => "видати в магазині\n", "courier" => "кур'єр: " + AddressOf(o) + "\n", _ => "пошта: " + AddressOf(o) + "\n" };
        return r;
    }
}
