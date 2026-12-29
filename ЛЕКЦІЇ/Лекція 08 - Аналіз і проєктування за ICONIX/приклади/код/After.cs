namespace After;

using Before;
using Shop;

/// <summary>Ціни та їхня історія (ФВ-10): окрема причина змін.</summary>
public class PriceBook
{
    private readonly Dictionary<string, decimal> prices = [];
    private readonly List<string> log = [];
    public void Change(string sku, decimal price)
    {
        if (price <= 0) throw new ArgumentException("Ціна має бути додатна");
        prices.TryGetValue(sku, out var old);
        log.Add($"{sku}: {old} -> {price}");
        prices[sku] = price;
    }
    public IReadOnlyList<string> History() => log;
}

/// <summary>Відсилання листів (ФВ-6).</summary>
public class Mailer
{
    private readonly List<string> outbox = [];
    private string host = "localhost";
    public void SetHost(string h) { host = h; }
    public void Send(string to, string text) { outbox.Add($"{host}|{to}|{text}"); }
    public int Count() => outbox.Count;
}

/// <summary>Те, що лишилося від комбайна: замовлення й залишки. Пошту й ціни винесено.</summary>
public class OrderDesk
{
    private readonly Dictionary<string, OrderData> orders = [];
    private readonly Dictionary<string, int> stock = [];
    private readonly HashSet<string> operations = [];
    private readonly Mailer mail;
    private int counter = 1000;
    public OrderDesk(Mailer mail) { this.mail = mail; }

    public void PutStock(string sku, int n) { stock[sku] = n; }
    public int Available(string sku) => stock.TryGetValue(sku, out int n) ? n : 0;

    public string Place(List<CartLine> lines, int storeId, string phone, string email, DateTime now)
    {
        if (lines.Count == 0 || lines.Count > 50) throw new InvalidOperationException("Кошик");
        if (phone.Length != 13 || !email.Contains('@')) throw new InvalidOperationException("Контакт");
        foreach (var l in lines)
        {
            if (l.Quantity < 1 || l.Quantity > 99) throw new InvalidOperationException("Кількість");
            if (Available(l.Sku) < l.Quantity) throw new InvalidOperationException("Бракує " + l.Sku);
        }
        foreach (var l in lines) stock[l.Sku] -= l.Quantity;
        var o = new OrderData { Number = "З-" + counter++, StoreId = storeId, Phone = phone, Email = email, Until = now.AddMinutes(30), Lines = lines };
        orders[o.Number] = o;
        return o.Number;
    }
    public decimal Total(string number) { decimal s = 0; foreach (var l in orders[number].Lines) s += l.Price * l.Quantity; return s; }
    public void Pay(string number, string operation, decimal amount, bool approved)
    {
        if (!operations.Add(operation)) return;
        var o = orders[number];
        if (!approved) { mail.Send(o.Email, "Відмова"); return; }
        if (o.Status != Status.New || amount != Total(number)) { mail.Send(o.Email, "Повертаємо кошти"); return; }
        o.Status = Status.Paid;
        string code = "";
        do { code = Random.Shared.Next(10000).ToString("0000"); } while (CodeUsed(o.StoreId, code));
        o.Code = code;
        mail.Send(o.Email, "Код " + code);
    }
    private bool CodeUsed(int storeId, string code) { foreach (var o in orders.Values) if (o.StoreId == storeId && o.Code == code) return true; return false; }
    public void CancelExpired(DateTime now)
    {
        foreach (var o in orders.Values)
            if (o.Status == Status.New && now >= o.Until) { o.Status = Status.Cancelled; foreach (var l in o.Lines) stock[l.Sku] += l.Quantity; mail.Send(o.Email, "Скасовано"); }
    }
}
