namespace Shop.Payments;

using Shop.Orders;

public enum BreakerState { Closed, Open, HalfOpen }

/// <summary>Запобіжник: після кількох відмов поспіль перестає звертатися до зовнішньої системи.</summary>
public class CircuitBreaker(IClock clock, int threshold, TimeSpan pause)
{
    private int failures; private DateTime openedAt;
    public BreakerState State { get; private set; } = BreakerState.Closed;

    public T Call<T>(Func<T> action)
    {
        if (State == BreakerState.Open)
        {
            if (clock.Now - openedAt < pause) throw new InvalidOperationException("Запобіжник розімкнено");
            State = BreakerState.HalfOpen;                                            // одна пробна спроба
        }
        try { var r = action(); failures = 0; State = BreakerState.Closed; return r; }
        catch (TimeoutException)
        {
            if (++failures >= threshold || State == BreakerState.HalfOpen) { State = BreakerState.Open; openedAt = clock.Now; }
            throw;
        }
    }
}

/// <summary>Чужа система за нашим інтерфейсом.</summary>
public interface IBankApi { string CreatePayment(string orderNumber, decimal amount); void Refund(string operationId, decimal amount); }

public class CardGateway(IBankApi api, CircuitBreaker breaker) : IPaymentGateway
{
    public string Start(string orderNumber, decimal amount) => breaker.Call(() => api.CreatePayment(orderNumber, amount));
}

/// <summary>Повертає гроші у відповідь на подію. Повторну подію впізнає за номером операції.</summary>
public class RefundHandler(IBankApi api) : IEventHandler
{
    private readonly HashSet<string> done = [];
    public void Handle(OrderEvent e)
    {
        if (e is not RefundRequested r || done.Contains(r.OperationId)) return;
        api.Refund(r.OperationId, r.Amount);                                          // може кинути TimeoutException
        done.Add(r.OperationId);                                                      // лише після успіху
    }
}
