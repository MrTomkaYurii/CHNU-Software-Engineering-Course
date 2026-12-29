namespace Step08;

public class Documents
{
    public string Receipt(Order o)
    {
        string r = "ЧЕК " + o.Number + "\n";
        foreach (var l in o.Lines) r += l.Name + " x" + l.Quantity + " = " + l.Cost.ToString("0.00") + "\n";
        if (o.Discount > 0) r += "знижка " + o.Discount.ToString("0.00") + "\n";
        r += "доставка " + o.DeliveryCost.ToString("0.00") + "\n";
        r += "разом " + o.Total.ToString("0.00") + "\n";
        return r;
    }

    public string Waybill(Order o)
    {
        string r = "НАКЛАДНА " + o.Number + "\n";
        foreach (var l in o.Lines) r += l.Name + " x" + l.Quantity + "\n";
        r += "вага " + o.Weight.ToString("0.00") + "\n";
        r += o.Delivery.WaybillLine(o.Customer.Address) + "\n";
        return r;
    }
}
