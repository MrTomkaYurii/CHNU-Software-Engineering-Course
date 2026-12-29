namespace Step01;

using System.Text;
using Common;

public class Harness : IHarness
{
    public string Run(Scenario s)
    {
        var m = new OrderManager(); var log = new StringBuilder();
        var id = m.Place("Олена", s.Phone, "Чернівці", "Головна", s.House, s.Delivery, [.. s.Items], s.Promo);
        log.AppendLine(id);
        if (id.StartsWith("ПОМИЛКА")) return log.ToString();
        foreach (var a in s.Actions.Split(',', StringSplitOptions.RemoveEmptyEntries)) log.AppendLine(a + ": " + m.ChangeStatus(id, a));
        log.Append(m.Receipt(id)).Append(m.Waybill(id));
        foreach (var t in m.Outbox) log.AppendLine(t);
        return log.ToString();
    }
}
