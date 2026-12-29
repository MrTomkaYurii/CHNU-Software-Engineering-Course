namespace Step00;

using Common;

public class Ord
{
    public string Num = "", Name = "", Phone = "", City = "", Street = "", House = "", Dt = "", St = "new";
    public List<string> Items = [];
    public decimal Sum, Disc, Del, Total;
}

public class OrderManager
{
    public Dictionary<string, Ord> Data = [];
    public List<string> Outbox = [];
    private int n = 1;
    private decimal w;          // вага, рахується в Place, потрібна для пошти
    private bool oldMode = false;

    // оформити замовлення
    public string Place(string name, string phone, string city, string street, string house, string dt, List<string> items, string promo)
    {
        if (items != null && items.Count > 0)
        {
            if (phone.StartsWith("+380") && phone.Length == 13)
            {
                if (dt == "store" || (city != "" && street != "" && house != ""))
                {
                    // рахуємо суму
                    decimal s = 0; decimal tea = 0; w = 0;
                    foreach (var i in items)
                    {
                        var p = i.Split(';');
                        if (!Catalog.Items.ContainsKey(p[0])) return "ПОМИЛКА: немає товару " + p[0];
                        var c = Catalog.Items[p[0]]; int q = int.Parse(p[1]);
                        if (q < 1 || q > 99) return "ПОМИЛКА: кількість";
                        s += c.Price * q;
                        w += c.Weight * q;
                        if (c.Category == "чай") tea += c.Price * q;
                    }
                    // знижка
                    decimal d = 0;
                    if (s >= 10000) d = s * 0.10m;
                    else if (s >= 5000) d = s * 0.05m;
                    // промокод, береться більша з двох знижок
                    if (promo == "TEA10") { if (tea * 0.10m > d) d = tea * 0.10m; }
                    else if (promo == "MINUS100") { if (s >= 1000 && 100 > d) d = 100; }
                    else if (promo != "") return "ПОМИЛКА: промокод";
                    // доставка
                    decimal del = 0;
                    switch (dt)
                    {
                        case "store": del = 0; break;
                        case "courier": del = s - d >= 2000 ? 0 : 120; break;
                        case "post": del = 70 + (w > 2 ? Math.Ceiling(w - 2) * 10 : 0); break;
                        default: return "ПОМИЛКА: доставка";
                    }
                    if (oldMode) { del = del * 1.2m; }
                    var o = new Ord { Num = "З-" + n++, Name = name, Phone = phone, City = city, Street = street, House = house, Dt = dt, Items = items, Sum = s, Disc = d, Del = del, Total = s - d + del };
                    Data[o.Num] = o;
                    // лист
                    string t = "";
                    if (dt == "store") t = "чекає в магазині";
                    if (dt == "courier") t = "кур'єр, " + city + ", " + street + ", " + house;
                    if (dt == "post") t = "пошта, " + city + ", " + street + ", " + house;
                    Outbox.Add(phone + ": " + name + ", замовлення " + o.Num + " прийнято, " + t + ", до сплати " + o.Total.ToString("0.00"));
                    return o.Num;
                }
                else return "ПОМИЛКА: адреса";
            }
            else return "ПОМИЛКА: телефон";
        }
        else return "ПОМИЛКА: порожній кошик";
    }

    // змінити стан
    public string Do(string num, string a)
    {
        var o = Data[num];
        if (a == "pay")
        {
            if (o.St == "new") { o.St = "paid"; Outbox.Add(o.Phone + ": " + o.Name + ", замовлення " + o.Num + " оплачено"); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (a == "send")
        {
            if (o.St == "paid" || (o.St == "new" && o.Dt == "store")) { o.St = "sent"; Outbox.Add(o.Phone + ": " + o.Name + ", замовлення " + o.Num + (o.Dt == "store" ? " можна забрати" : " у дорозі")); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (a == "done")
        {
            if (o.St == "sent") { o.St = "done"; return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        else if (a == "cancel")
        {
            if (o.St == "new") { o.St = "cancelled"; Outbox.Add(o.Phone + ": " + o.Name + ", замовлення " + o.Num + " скасовано"); return "ок"; }
            else if (o.St == "paid") { o.St = "cancelled"; Outbox.Add(o.Phone + ": " + o.Name + ", замовлення " + o.Num + " скасовано, повертаємо " + o.Total.ToString("0.00")); return "ок"; }
            else return "ПОМИЛКА: не можна";
        }
        return "ПОМИЛКА: дія";
    }

    // чек для покупця
    public string Receipt(string num)
    {
        var o = Data[num];
        string r = "ЧЕК " + o.Num + "\n";
        foreach (var i in o.Items) { var p = i.Split(';'); var c = Catalog.Items[p[0]]; r += c.Name + " x" + p[1] + " = " + (c.Price * int.Parse(p[1])).ToString("0.00") + "\n"; }
        if (o.Disc > 0) r += "знижка " + o.Disc.ToString("0.00") + "\n";
        r += "доставка " + o.Del.ToString("0.00") + "\n";
        r += "разом " + o.Total.ToString("0.00") + "\n";
        return r;
    }

    // накладна для складу
    public string Waybill(string num)
    {
        var o = Data[num];
        string r = "НАКЛАДНА " + o.Num + "\n";
        decimal ww = 0;
        foreach (var i in o.Items) { var p = i.Split(';'); var c = Catalog.Items[p[0]]; r += c.Name + " x" + p[1] + "\n"; ww += c.Weight * int.Parse(p[1]); }
        r += "вага " + ww.ToString("0.00") + "\n";
        if (o.Dt == "store") r += "видати в магазині\n";
        else if (o.Dt == "courier") r += "кур'єр: " + o.City + ", " + o.Street + ", " + o.House + "\n";
        else if (o.Dt == "post") r += "пошта: " + o.City + ", " + o.Street + ", " + o.House + "\n";
        return r;
    }

    // вивантаження для старої бухгалтерії (не використовується з 2019)
    public string ExportOld(string num)
    {
        var o = Data[num];
        return o.Num + "#" + o.Sum + "#" + o.Total;
    }
}
