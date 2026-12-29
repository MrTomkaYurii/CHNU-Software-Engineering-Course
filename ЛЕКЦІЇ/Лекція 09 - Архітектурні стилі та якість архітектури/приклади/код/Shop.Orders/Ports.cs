namespace Shop.Orders;

public record Shortage(string Sku, int Available);
public class ConcurrencyException(string number) : Exception($"{number}: рядок уже змінив хтось інший");

// Порти, через які ядро звертається назовні. Реалізації живуть в інших модулях.

public interface IOrderRepository { string NextNumber(); void Save(Order order); Order? Find(string number); IReadOnlyList<string> Expired(DateTime now); }
public interface IStock { IReadOnlyList<Shortage> TryReserve(string orderNumber, IReadOnlyList<OrderItem> items); void Release(string orderNumber); }
public interface IOutbox { void Add(OrderEvent e); }

/// <summary>Одна транзакція: або збережеться все, або нічого.</summary>
public interface IUnitOfWork : IDisposable
{
    IOrderRepository Orders { get; }
    IStock Stock { get; }
    IOutbox Outbox { get; }
    void Commit();
}
public interface IDatabase { IUnitOfWork Begin(); }

public interface IPaymentGateway { string Start(string orderNumber, decimal amount); }
public interface IEventHandler { void Handle(OrderEvent e); }
public interface IClock { DateTime Now { get; } }
