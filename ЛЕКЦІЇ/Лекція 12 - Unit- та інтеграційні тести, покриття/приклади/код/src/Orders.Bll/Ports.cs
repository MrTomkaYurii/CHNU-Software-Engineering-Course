namespace Orders.Bll;

public record Line(string Sku, int Quantity);
public record Product(string Sku, string Name, decimal Price);
public record Shortage(string Sku, int Available);

public interface ICatalog { Task<Product?> FindAsync(string sku); }

public interface IStock
{
    /// <summary>Резервує всі рядки або жодного; повертає, чого бракує.</summary>
    Task<IReadOnlyList<Shortage>> TryReserveAsync(IReadOnlyList<Line> lines);
    Task ReleaseAsync(IReadOnlyList<Line> lines);
}

public interface IOrderRepository
{
    Task AddAsync(Order order);
    Task<Order?> FindAsync(string number);
    Task<IReadOnlyList<Order>> OfStoreAsync(int storeId);
    Task<IReadOnlyList<Order>> OverdueAsync(DateTimeOffset now);
    Task SaveAsync();
}

public interface IPaymentGateway
{
    Task<string> StartAsync(string orderNumber, decimal amount);
    Task RefundAsync(string operationId, decimal amount);
}

public interface INotifier { Task SendAsync(string phone, string text); }
public interface INumbers { string Next(); }
