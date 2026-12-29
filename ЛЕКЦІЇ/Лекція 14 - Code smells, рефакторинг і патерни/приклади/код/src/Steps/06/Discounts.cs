namespace Step06;

/// <summary>Правило знижки. Нове правило означає новий клас і рядок у переліку.</summary>
public interface IDiscount { decimal For(Order o); }

public class VolumeDiscount : IDiscount
{
    private static readonly (decimal From, decimal Rate)[] steps = [(10_000m, 0.10m), (5_000m, 0.05m)];
    public decimal For(Order o) => o.Subtotal * steps.FirstOrDefault(s => o.Subtotal >= s.From).Rate;
}

public class TeaDiscount(decimal rate) : IDiscount { public decimal For(Order o) => o.TeaCost * rate; }

public class FixedDiscount(decimal amount, decimal from) : IDiscount { public decimal For(Order o) => o.Subtotal >= from ? amount : 0; }

/// <summary>Null-об'єкт: промокоду немає, а перевіряти на null не треба.</summary>
public class NoDiscount : IDiscount { public decimal For(Order o) => 0; }

/// <summary>Композит: набір знижок поводиться як одна, береться найбільша.</summary>
public class BestOf(params IDiscount[] rules) : IDiscount { public decimal For(Order o) => rules.Max(r => r.For(o)); }

public static class Discounts
{
    private static readonly Dictionary<string, IDiscount> promos = new() { [""] = new NoDiscount(), ["TEA10"] = new TeaDiscount(0.10m), ["MINUS100"] = new FixedDiscount(100m, 1_000m) };
    public static IDiscount With(string promo) => promos.TryGetValue(promo, out var p) ? new BestOf(new VolumeDiscount(), p) : throw new OrderException("промокод");
}
