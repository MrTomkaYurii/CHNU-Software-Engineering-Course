namespace Step09;

/// <summary>Кістяк документа однаковий: заголовок, рядки, підсумок. Нащадок заповнює місця, що різняться.</summary>
public abstract class Document
{
    public string Print(Order o) => string.Concat(new[] { Title + " " + o.Number }.Concat(o.Lines.Select(Line)).Concat(Footer(o)).Select(s => s + "\n"));

    protected abstract string Title { get; }
    protected virtual string Line(OrderLine l) => l.Name + " x" + l.Quantity;
    protected abstract IEnumerable<string> Footer(Order o);
}

public class Receipt : Document
{
    protected override string Title => "ЧЕК";
    protected override string Line(OrderLine l) => base.Line(l) + " = " + l.Cost.ToString("0.00");
    protected override IEnumerable<string> Footer(Order o)
    {
        if (o.Discount > 0) yield return "знижка " + o.Discount.ToString("0.00");
        yield return "доставка " + o.DeliveryCost.ToString("0.00");
        yield return "разом " + o.Total.ToString("0.00");
    }
}

public class Waybill : Document
{
    protected override string Title => "НАКЛАДНА";
    protected override IEnumerable<string> Footer(Order o)
    {
        yield return "вага " + o.Weight.ToString("0.00");
        yield return o.Delivery.WaybillLine(o.Customer.Address);
    }
}
