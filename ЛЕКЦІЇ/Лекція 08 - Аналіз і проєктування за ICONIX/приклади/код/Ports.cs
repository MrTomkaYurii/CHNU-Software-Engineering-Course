namespace Shop;

public record CartLine(string Sku, string Name, decimal Price, int Quantity);
public record Shortage(string Sku, int Available);

public interface ICartStore { IReadOnlyList<CartLine> Lines(string cartId); void Clear(string cartId); }

public interface IStock
{
    /// <summary>Резервує все або нічого. Порожній список означає успіх.</summary>
    IReadOnlyList<Shortage> TryReserve(string orderNumber, int storeId, IReadOnlyList<CartLine> lines, DateTime until);
    void Release(string orderNumber);
}

public interface IOrderRepository
{
    string NextNumber();
    void Save(Order order);
    Order? Find(string number);
    IReadOnlyList<Order> Unpaid();
    bool IsCodeInUse(int storeId, string code);
}

public interface IPaymentGateway
{
    string Start(string orderNumber, decimal amount);             // повертає адресу сторінки банку
    void Refund(string operationId, decimal amount);
}

public interface INotifier { void Send(Recipient to, string text); }
public interface IClock { DateTime Now { get; } }
public interface ICodeSource { string NewCode(); }
