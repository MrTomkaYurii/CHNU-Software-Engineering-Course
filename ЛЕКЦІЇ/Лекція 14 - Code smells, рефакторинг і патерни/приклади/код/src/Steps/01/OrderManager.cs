namespace Step01;

using Common;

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
    private decimal weight;

    public string Place(string name, string phone, string city, string street, string house, string delivery, List<string> items, string promo)
    {
        if (items != null && items.Count > 0)
        {
            if (phone.StartsWith("+380") && phone.Length == 13)
            {
                if (delivery == "store" || (city != "" && street != "" && house != ""))
                {
                    decimal subtotal = 0; decimal teaCost = 0; weight = 0;
                    foreach (var i in items)
                    {
                        var p = i.Split(';');
                        if (!Catalog.Items.ContainsKey(p[0])) return "ПОМИЛКА: немає товару " + p[0];
                        var c = Catalog.Items[p[0]]; int quantity = int.Parse(p[1]);
                        if (quantity < 1 || quantity > MaxQuantity) return "ПОМИЛКА: кількість";
                        subtotal += c.Price * quantity;
                        weight += c.Weight * quantity;
                        if (c.Category == "чай") teaCost += c.Price * quantity;
                    }
                    decimal discount = 0;
                    if (subtotal >= BigOrder) discount = subtotal * BigRate;
                    else if (subtotal >= MediumOrder) discount = subtotal * MediumRate;
                    if (promo == "TEA10") { if (teaCost * TeaRate > discount) discount = teaCost * TeaRate; }
                    else if (promo == "MINUS100") { if (subtotal >= FixedPromoFrom && FixedPromo > discount) discount = FixedPromo; }
                    else if (promo != "") return "ПОМИЛКА: промокод";
                    decimal deliveryCost = 0;
                    switch (delivery)
                    {
                        case "store": deliveryCost = 0; break;
                        case "courier": deliveryCost = subtotal - discount >= FreeCourierFrom ? 0 : CourierCost; break;
                        case "post": deliveryCost = PostBase + (weight > PostFreeWeight ? Math.Ceiling(weight - PostFreeWeight) * PostPerKg : 0); break;
                        default: return "ПОМИЛКА: доставка";
                    }
                    var o = new Order { Number = "З-" + lastNumber++, CustomerName = name, Phone = phone, City = city, Street = street, House = house, Delivery = delivery, Items = items, Subtotal = subtotal, Discount = discount, DeliveryCost = deliveryCost, Total = subtotal - discount + deliveryCost };
                    orders[o.Number] = o;
                    string t = "";
                    if (delivery == "store") t = "чекає в магазині";
                    if (delivery == "courier") t = "кур'єр, " + city + ", " + street + ", " + house;
                    if (delivery == "post") t = "пошта, " + city + ", " + street + ", " + house;
                    Outbox.Add(phone + ": " + name + ", замовлення " + o.Number + " прийнято, " + t + ", до сплати " + o.Total.ToString("0.00"));
                    return o.Number;
                }
                else return "ПОМИЛКА: адреса";
            }
            else return "ПОМИЛКА: телефон";
        }
        else return "ПОМИЛКА: порожній кошик";
    }

    public string ChangeStatus(string number, string action)
    {
        var o = orders[number];
        if (action == "pay")
        {
            if (o.Status == "new") { o.Status = "paid"; Outbox.Add(o.Phone + ": " + o.CustomerName + ", замовлення " + o.Number + " оплачено"); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (action == "send")
        {
            if (o.Status == "paid" || (o.Status == "new" && o.Delivery == "store")) { o.Status = "sent"; Outbox.Add(o.Phone + ": " + o.CustomerName + ", замовлення " + o.Number + (o.Delivery == "store" ? " можна забрати" : " у дорозі")); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (action == "done")
        {
            if (o.Status == "sent") { o.Status = "done"; return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (action == "cancel")
        {
            if (o.Status == "new") { o.Status = "cancelled"; Outbox.Add(o.Phone + ": " + o.CustomerName + ", замовлення " + o.Number + " скасовано"); return "ок"; }
            else if (o.Status == "paid") { o.Status = "cancelled"; Outbox.Add(o.Phone + ": " + o.CustomerName + ", замовлення " + o.Number + " скасовано, повертаємо " + o.Total.ToString("0.00")); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        return "ПОМИЛКА: дія";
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
        decimal weight = 0;
        foreach (var i in o.Items) { var p = i.Split(';'); var c = Catalog.Items[p[0]]; r += c.Name + " x" + p[1] + "\n"; weight += c.Weight * int.Parse(p[1]); }
        r += "вага " + weight.ToString("0.00") + "\n";
        if (o.Delivery == "store") r += "видати в магазині\n";
        else if (o.Delivery == "courier") r += "кур'єр: " + o.City + ", " + o.Street + ", " + o.House + "\n";
        else if (o.Delivery == "post") r += "пошта: " + o.City + ", " + o.Street + ", " + o.House + "\n";
        return r;
    }
}
