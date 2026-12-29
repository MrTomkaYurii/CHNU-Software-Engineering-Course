namespace Shop.Notifications;

using Shop.Orders;

public interface IMailServer { void Send(string address, string text); }

/// <summary>Перетворює події на листи. Уже надіслане не надсилає вдруге.</summary>
public class MailHandler(IMailServer server) : IEventHandler
{
    private readonly HashSet<Guid> seen = [];
    public void Handle(OrderEvent e)
    {
        if (seen.Contains(e.Id)) return;
        string? text = e switch
        {
            OrderPaid p => $"Замовлення {p.OrderNumber} оплачено. Код видачі {p.PickupCode}",
            PaymentRejected r => $"Банк відхилив оплату {r.OrderNumber}. Резерв діє до {r.ReservedUntil:HH:mm}",
            RefundRequested r => $"Кошти за {r.OrderNumber} повертаємо на вашу картку",
            OrderCancelled c => $"Замовлення {c.OrderNumber} скасовано: оплати не було 30 хвилин",
            _ => null,
        };
        if (text != null) server.Send(e.Recipient.Email, text);                       // може кинути IOException
        seen.Add(e.Id);
    }
}
