namespace Step05Mistake;

using System.Text;
using Common;

public class Harness : IHarness
{
    public string Run(Scenario s)
    {
        var m = new OrderManager(); var log = new StringBuilder(); string id;
        try { id = m.Place(new(new("Олена", s.Phone, new("Чернівці", "Головна", s.House)), s.Delivery, [.. s.Items.Select(i => i.Split(';')).Select(p => (p[0], int.Parse(p[1])))], s.Promo)); }
        catch (OrderException e) { return log.AppendLine(e.Message).ToString(); }
        log.AppendLine(id);
        foreach (var a in s.Actions.Split(',', StringSplitOptions.RemoveEmptyEntries))
            try { m.ChangeStatus(id, a); log.AppendLine(a + ": ок"); }
            catch (OrderException e) { log.AppendLine(a + ": " + e.Message); }
        log.Append(m.Receipt(id)).Append(m.Waybill(id));
        foreach (var t in m.Outbox) log.AppendLine(t);
        return log.ToString();
    }
}
