using System.Text;
using RabbitMQ.Client;
using RabbitMQ.Client.Events;

namespace Shop.Core;

/// Черга замовлень у RabbitMQ. З'єднання відкривається під час першого звертання й живе до кінця програми.
public class Broker(string url)
{
    private const string Queue = "orders";
    private readonly SemaphoreSlim gate = new(1);
    private IChannel? channel;

    public async Task PublishAsync(int orderId)
    {
        var c = await OpenAsync();
        await c.BasicPublishAsync("", Queue, true, new BasicProperties { Persistent = true }, Encoding.UTF8.GetBytes(orderId.ToString()));
    }

    public async Task ConsumeAsync(Func<int, Task> handle)
    {
        var c = await OpenAsync();
        await c.BasicQosAsync(0, 1, false);
        var consumer = new AsyncEventingBasicConsumer(c);
        consumer.ReceivedAsync += async (_, message) =>
        {
            await handle(int.Parse(Encoding.UTF8.GetString(message.Body.Span)));
            await c.BasicAckAsync(message.DeliveryTag, false);      // підтверджуємо лише після роботи
        };
        await c.BasicConsumeAsync(Queue, false, consumer);
    }

    public async Task<bool> IsAliveAsync()
    {
        try { return (await OpenAsync()).IsOpen; }
        catch (Exception) { return false; }
    }

    private async Task<IChannel> OpenAsync()
    {
        await gate.WaitAsync();
        try
        {
            if (channel is { IsOpen: true }) return channel;
            var connection = await new ConnectionFactory { Uri = new(url) }.CreateConnectionAsync();
            channel = await connection.CreateChannelAsync();
            await channel.QueueDeclareAsync(Queue, durable: true, exclusive: false, autoDelete: false);
            return channel;
        }
        finally { gate.Release(); }
    }
}
