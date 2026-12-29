namespace Step09;

/// <summary>Стан замовлення. Базовий клас забороняє все, нащадок дозволяє своє.</summary>
public abstract class OrderState
{
    public virtual void Pay(Order o) => throw new OrderException("не можна");
    public virtual void Send(Order o) => throw new OrderException("не можна");
    public virtual void Finish(Order o) => throw new OrderException("не можна");
    public virtual void Cancel(Order o) => throw new OrderException("не можна");
}

public class New : OrderState
{
    public override void Pay(Order o) => o.Become(new Paid(), "оплачено");
    public override void Send(Order o) { if (!o.Delivery.CanSendUnpaid) base.Send(o); o.Become(new Sent(), o.Delivery.Dispatched); }
    public override void Cancel(Order o) => o.Become(new Closed(), "скасовано");
}

public class Paid : OrderState
{
    public override void Send(Order o) => o.Become(new Sent(), o.Delivery.Dispatched);
    public override void Cancel(Order o) => o.Become(new Closed(), "скасовано, повертаємо " + o.Total.ToString("0.00"));
}

public class Sent : OrderState { public override void Finish(Order o) => o.Become(new Closed()); }

public class Closed : OrderState;
