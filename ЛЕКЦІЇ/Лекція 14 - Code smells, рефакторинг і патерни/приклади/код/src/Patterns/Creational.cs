namespace Patterns.Creational;

// ---------- Factory Method: базовий клас знає, коли створювати, нащадок знає, що саме ----------
public interface IMessage { string Send(string to, string text); }
public class Sms : IMessage { public string Send(string to, string text) => $"SMS {to}: {(text.Length <= 70 ? text : text[..69] + "…")}"; }
public class Email : IMessage { public string Send(string to, string text) => $"Лист {to}: {text}"; }

public abstract class Reminder
{
    protected abstract IMessage CreateMessage();                       // фабричний метод
    public string Remind(string to, string number) => CreateMessage().Send(to, $"Замовлення {number} чекає на вас");
}
public class SmsReminder : Reminder { protected override IMessage CreateMessage() => new Sms(); }
public class EmailReminder : Reminder { protected override IMessage CreateMessage() => new Email(); }

// ---------- Abstract Factory: ціле сімейство узгоджених об'єктів ----------
public interface IMoneyFormat { string Show(decimal x); }
public interface ITax { decimal For(decimal price); }
public interface ICountryKit { IMoneyFormat Money(); ITax Tax(); }

public class UkraineKit : ICountryKit
{
    class Hryvnia : IMoneyFormat { public string Show(decimal x) => $"{x:0.00} грн"; }
    class Vat20 : ITax { public decimal For(decimal price) => price * 0.20m; }
    public IMoneyFormat Money() => new Hryvnia();
    public ITax Tax() => new Vat20();
}
public class PolandKit : ICountryKit
{
    class Zloty : IMoneyFormat { public string Show(decimal x) => $"{x:0.00} zł"; }
    class Vat23 : ITax { public decimal For(decimal price) => price * 0.23m; }
    public IMoneyFormat Money() => new Zloty();
    public ITax Tax() => new Vat23();
}
public class Checkout(ICountryKit kit) { public string Total(decimal net) => kit.Money().Show(net + kit.Tax().For(net)); }

// ---------- Builder: складний об'єкт кроками, наприкінці перевірка цілого ----------
public record Report(string Title, IReadOnlyList<string> Columns, DateOnly From, DateOnly To, int? Top);
public class ReportBuilder(string title)
{
    private readonly List<string> columns = []; private DateOnly from, to; private int? top;
    public ReportBuilder Column(string name) { columns.Add(name); return this; }
    public ReportBuilder Between(DateOnly a, DateOnly b) { from = a; to = b; return this; }
    public ReportBuilder TopRows(int n) { top = n; return this; }
    public Report Build()
    {
        if (columns.Count == 0) throw new InvalidOperationException("Звіт без стовпців");
        if (to < from) throw new InvalidOperationException("Період навпаки");
        return new(title, [.. columns], from, to, top);
    }
}

// ---------- Prototype: у C# його роль грають записи та вираз with ----------
public record Promo(string Code, decimal Rate, DateOnly Until);

// ---------- Singleton: одна копія на процес, створена безпечно й ліниво ----------
public sealed class OrderNumbers
{
    private static readonly Lazy<OrderNumbers> instance = new(() => new());
    public static OrderNumbers Instance => instance.Value;
    private int last;
    private OrderNumbers() { }
    public int Next() => Interlocked.Increment(ref last);
}
