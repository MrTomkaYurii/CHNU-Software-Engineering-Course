using System.Net;
using Orders.Api;

namespace Orders.UnitTests.Api;

public class HttpPaymentGatewayTests
{
    /// <summary>Підставний обробник: справжній HttpClient, але без мережі.</summary>
    private class StubHandler(HttpStatusCode status, string json) : HttpMessageHandler
    {
        public string? Sent { get; private set; }
        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage r, CancellationToken ct)
        {
            Sent = $"{r.Method} {r.RequestUri} {await r.Content!.ReadAsStringAsync(ct)}";
            return new(status) { Content = new StringContent(json, System.Text.Encoding.UTF8, "application/json") };
        }
    }

    [Fact]
    public async Task Start_SendsOrderAndReturnsPage()
    {
        var handler = new StubHandler(HttpStatusCode.OK, """{"page":"https://bank/pay/7"}""");
        var gateway = new HttpPaymentGateway(new HttpClient(handler) { BaseAddress = new("https://bank/") });

        Assert.Equal("https://bank/pay/7", await gateway.StartAsync("A-1", 400m));
        Assert.Equal("""POST https://bank/payments {"orderNumber":"A-1","amount":400}""", handler.Sent);
    }

    [Fact]
    public async Task Start_BankDown_Throws()
    {
        var gateway = new HttpPaymentGateway(new HttpClient(new StubHandler(HttpStatusCode.ServiceUnavailable, "")) { BaseAddress = new("https://bank/") });
        await Assert.ThrowsAsync<HttpRequestException>(() => gateway.StartAsync("A-1", 400m));
    }
}
