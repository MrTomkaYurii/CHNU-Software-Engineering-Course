using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Mvc.Testing;
using Shop.Core;
using Testcontainers.PostgreSql;
using Testcontainers.RabbitMq;

namespace Shop.ApiTests;

/// Справжні PostgreSQL і RabbitMQ в контейнерах, одні на весь клас.
public class ShopFixture : IAsyncLifetime
{
    private readonly PostgreSqlContainer database = new PostgreSqlBuilder("postgres:18-alpine").Build();
    private readonly RabbitMqContainer broker = new RabbitMqBuilder("rabbitmq:4-alpine").Build();
    private WebApplicationFactory<Program>? factory;
    public HttpClient Client { get; private set; } = null!;
    public Database Database => new(database.GetConnectionString());

    public async ValueTask InitializeAsync()
    {
        await Task.WhenAll(database.StartAsync(), broker.StartAsync());
        factory = new WebApplicationFactory<Program>().WithWebHostBuilder(host => host
            .UseSetting("ConnectionStrings:Shop", database.GetConnectionString())
            .UseSetting("Broker:Url", broker.GetConnectionString()));
        Client = factory.CreateClient();
    }

    public async ValueTask DisposeAsync()
    {
        if (factory is not null) await factory.DisposeAsync();
        await Task.WhenAll(database.DisposeAsync().AsTask(), broker.DisposeAsync().AsTask());
    }
}

public class OrdersTests(ShopFixture shop) : IClassFixture<ShopFixture>
{
    private static CancellationToken Stop => TestContext.Current.CancellationToken;

    [Fact]
    public async Task Catalog_returns_products_ordered_by_price()
    {
        var products = await shop.Client.GetFromJsonAsync<List<Product>>("/catalog", Stop);
        Assert.Equal(["TEA", "CUP", "POT"], products!.Select(p => p.Sku));
    }

    [Fact]
    public async Task Accepted_order_can_be_found()
    {
        var created = await shop.Client.PostAsJsonAsync("/orders", new OrderRequest("+380501112233", "TEA", 2), Stop);
        Assert.Equal(HttpStatusCode.Created, created.StatusCode);
        var order = await shop.Client.GetFromJsonAsync<Order>(created.Headers.Location, Stop);
        Assert.Equal(("TEA", 2, "нове"), (order!.Sku, order.Quantity, order.Status));
    }

    [Fact]
    public async Task Status_change_is_visible_through_api()
    {
        var created = await shop.Client.PostAsJsonAsync("/orders", new OrderRequest("+380501112233", "CUP", 1), Stop);
        var id = (await shop.Client.GetFromJsonAsync<Order>(created.Headers.Location, Stop))!.Id;
        await shop.Database.SetStatusAsync(id, "зібрано");
        Assert.Equal("зібрано", (await shop.Client.GetFromJsonAsync<Order>($"/orders/{id}", Stop))!.Status);
    }

    [Fact]
    public async Task Unknown_product_is_rejected()
    {
        var response = await shop.Client.PostAsJsonAsync("/orders", new OrderRequest("+380501112233", "NONE", 1), Stop);
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Theory]
    [InlineData("/health/live")]
    [InlineData("/health/ready")]
    public async Task Probes_answer(string path) =>
        Assert.Equal(HttpStatusCode.OK, (await shop.Client.GetAsync(path, Stop)).StatusCode);
}
