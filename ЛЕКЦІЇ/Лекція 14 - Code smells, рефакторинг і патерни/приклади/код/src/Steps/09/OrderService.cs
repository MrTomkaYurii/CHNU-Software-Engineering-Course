namespace Step09;

/// <summary>Сценарії роботи із замовленням. Правил тут немає: вони в Order, IDelivery, IDiscount та OrderState.</summary>
public class OrderService(IOrderStore store, INotifier notifier)
{
    public string Place(OrderRequest request)
    {
        var delivery = Deliveries.Find(request.Delivery);
        CheckContacts(request, delivery);
        var o = new Order { Number = store.NextNumber(), Customer = request.Customer, Delivery = delivery!, Lines = [.. request.Items.Select(i => new OrderLine(i.Sku, i.Quantity))] };
        o.Discount = Discounts.With(request.Promo).For(o);
        if (delivery == null) throw new OrderException("доставка");
        o.DeliveryCost = delivery.CostFor(o);
        store.Add(o);
        o.Changed += notifier.Notify;
        o.Accept();
        return o.Number;
    }

    private static void CheckContacts(OrderRequest request, IDelivery? delivery)
    {
        if (request.Items.Count == 0) throw new OrderException("порожній кошик");
        if (!request.Customer.HasValidPhone) throw new OrderException("телефон");
        if (delivery is not { NeedsAddress: false } && !request.Customer.Address.IsComplete) throw new OrderException("адреса");
    }

    public void Pay(string number) => store.Get(number).Pay();
    public void Send(string number) => store.Get(number).Send();
    public void Finish(string number) => store.Get(number).Finish();
    public void Cancel(string number) => store.Get(number).Cancel();
}
