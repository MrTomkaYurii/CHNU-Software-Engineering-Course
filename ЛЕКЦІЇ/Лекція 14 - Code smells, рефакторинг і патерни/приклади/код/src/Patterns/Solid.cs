namespace Patterns.Solid;

// ---------- LSP: квадрат, який не є прямокутником ----------
public class Rectangle { public virtual int Width { get; set; } public virtual int Height { get; set; } public int Area => Width * Height; }
public class Square : Rectangle
{
    public override int Width { get => base.Width; set { base.Width = value; base.Height = value; } }
    public override int Height { get => base.Height; set { base.Width = value; base.Height = value; } }
}

// ---------- DI: Singleton, що захопив Scoped ----------
public class DbSession { public Guid Id { get; } = Guid.NewGuid(); }
public class PriceCache(DbSession session) { public Guid SessionId => session.Id; }

// ---------- Service Locator: залежність, якої не видно в конструкторі ----------
public static class Locator { public static readonly Dictionary<Type, object> Services = []; public static T Get<T>() => (T)Services[typeof(T)]; }
public class HiddenDependency { public string Hi() => Locator.Get<Func<string>>()(); }
