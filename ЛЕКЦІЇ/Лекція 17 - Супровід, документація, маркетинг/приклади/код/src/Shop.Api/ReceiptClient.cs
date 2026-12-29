using System.Threading.Channels;

namespace Shop.Api;

public enum ReceiptMode { Wait, Queue }

/// <summary>Служба електронних чеків. Чужа програма, за яку ми не відповідаємо.</summary>
public class ReceiptClient(IConfiguration settings, ShopMetrics metrics, ILogger<ReceiptClient> log) : BackgroundService
{
    public const int MaxConnections = 20;
    private readonly Channel<OrderView> queue = Channel.CreateUnbounded<OrderView>();

    // Вада, через яку стався інцидент: часу очікування не задано, а стандартні 100 с це дуже багато.
    private readonly HttpClient http = new(new SocketsHttpHandler { MaxConnectionsPerServer = MaxConnections })
        { BaseAddress = new Uri(settings["Receipts:Url"] ?? "http://localhost:5190") };

    public ReceiptMode Mode { get; set; } = ReceiptMode.Wait;

    public async Task IssueAsync(OrderView order, CancellationToken stop)
    {
        if (Mode == ReceiptMode.Wait) { await SendAsync(order, stop); return; }
        metrics.Pending(+1);
        await queue.Writer.WriteAsync(order, stop);        // покупець не чекає: чек надійде згодом
    }

    protected override async Task ExecuteAsync(CancellationToken stop)
    {
        await foreach (var order in queue.Reader.ReadAllAsync(stop))
        {
            await SendAsync(order, stop);
            metrics.Pending(-1);
        }
    }

    private async Task SendAsync(OrderView order, CancellationToken stop)
    {
        var response = await http.PostAsJsonAsync("/receipts", order, stop);
        response.EnsureSuccessStatusCode();
        log.LogInformation("Чек до замовлення {OrderNumber} створено", order.Number);
    }
}
