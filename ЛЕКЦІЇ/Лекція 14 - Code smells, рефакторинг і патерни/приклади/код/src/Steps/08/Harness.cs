namespace Step08;

using System.Text;
using Common;

public class Harness : IHarness
{
    public string Run(Scenario s)
    {
        var store = new MemoryStore(); var outbox = new Outbox(); var docs = new Documents(); var m = new OrderService(store, outbox); var log = new StringBuilder(); string id;
        try { id = m.Place(new(new("Олена", s.Phone, new("Чернівці", "Головна", s.House)), s.Delivery, [.. s.Items.Select(i => i.Split(';')).Select(p => (p[0], int.Parse(p[1])))], s.Promo)); }
        catch (OrderException e) { return log.AppendLine(e.Message).ToString(); }
        log.AppendLine(id);
        foreach (var a in s.Actions.Split(',', StringSplitOptions.RemoveEmptyEntries))
            try { Do(m, id, a); log.AppendLine(a + ": ок"); }
            catch (OrderException e) { log.AppendLine(a + ": " + e.Message); }
        log.Append(docs.Receipt(store.Get(id))).Append(docs.Waybill(store.Get(id)));
        foreach (var t in outbox.Messages) log.AppendLine(t);
        return log.ToString();
    }

    private static void Do(OrderService m, string id, string action)
    {
        switch (action)
        {
            case "pay": m.Pay(id); break;
            case "send": m.Send(id); break;
            case "done": m.Finish(id); break;
            case "cancel": m.Cancel(id); break;
            default: throw new OrderException("дія");
        }
    }
}
