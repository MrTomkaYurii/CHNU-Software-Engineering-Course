namespace Before;

using Shop;

public enum Status { New, Paid, Cancelled }
public class OrderData { public string Number = ""; public int StoreId; public Status Status; public string Phone = "", Email = "", Code = ""; public DateTime Until; public List<CartLine> Lines = []; }

/// <summary>Той самий обсяг роботи, зібраний в один клас. Приклад для метрик, не для наслідування.</summary>
public class OrderManager
{
    private readonly Dictionary<string, OrderData> orders = [];
    private readonly Dictionary<string, int> stock = [];
    private readonly Dictionary<string, decimal> prices = [];
    private readonly List<string> priceLog = [];
    private readonly HashSet<string> operations = [];
    private readonly List<string> outbox = [];
    private string smtpHost = "localhost";
    private int counter = 1000;

    public void SetSmtp(string host) { smtpHost = host; }
    public void SendMail(string to, string text) { outbox.Add($"{smtpHost}|{to}|{text}"); }
    public int MailCount() => outbox.Count;

    public void ChangePrice(string sku, decimal price)
    {
        if (price <= 0) throw new ArgumentException("Ціна має бути додатна");
        prices.TryGetValue(sku, out var old);
        priceLog.Add($"{sku}: {old} -> {price}");
        prices[sku] = price;
    }
    public IReadOnlyList<string> PriceHistory() => priceLog;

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
        if (!approved) { SendMail(o.Email, "Відмова"); return; }
        if (o.Status != Status.New || amount != Total(number)) { SendMail(o.Email, "Повертаємо кошти"); return; }
        o.Status = Status.Paid;
        string code = "";
        do { code = Random.Shared.Next(10000).ToString("0000"); } while (CodeUsed(o.StoreId, code));
        o.Code = code;
        SendMail(o.Email, "Код " + code);
    }
    private bool CodeUsed(int storeId, string code) { foreach (var o in orders.Values) if (o.StoreId == storeId && o.Code == code) return true; return false; }
    public void CancelExpired(DateTime now)
    {
        foreach (var o in orders.Values)
            if (o.Status == Status.New && now >= o.Until) { o.Status = Status.Cancelled; foreach (var l in o.Lines) stock[l.Sku] += l.Quantity; SendMail(o.Email, "Скасовано"); }
    }
}
