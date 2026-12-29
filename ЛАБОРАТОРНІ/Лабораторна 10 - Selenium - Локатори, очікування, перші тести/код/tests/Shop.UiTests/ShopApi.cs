using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;

namespace Shop.UiTests;

/// <summary>
/// Готує й перевіряє стан повз сторінки: швидко та без зайвих причин упасти.
/// Покупець завжди той самий, товар теж: шоколад, якого на полиці найбільше.
/// </summary>
public sealed class ShopApi(string url) : IDisposable
{
    private const string Phone = "+380501234567";
    private readonly HttpClient http = new() { BaseAddress = new Uri(url) };

    /// <summary>Оформлене, оплачене й зібране замовлення: касирові лишилося його видати.</summary>
    public async Task<(string Number, string Code)> ReadyOrder(int store = 1)
    {
        var placed = await Post("/api/orders", new
        {
            storeId = store, name = "Олена", phone = Phone, email = "olena@example.com",
            lines = new[] { new { sku = "CHO-01", quantity = 1 } }
        });
        var number = placed.GetProperty("orderNumber").GetString()!;
        var amount = (await Read(number)).GetProperty("total").GetDecimal();
        await Post("/bank-simulator", new { orderNumber = number, amount, approve = true });

        var signIn = await Post("/api/auth/login", new { login = "cashier" + store, password = "Shop-2026" });
        http.DefaultRequestHeaders.Authorization =
            new AuthenticationHeaderValue("Bearer", signIn.GetProperty("token").GetString());
        await Post($"/api/store/orders/{number}/ready", new { });
        return (number, (await Read(number)).GetProperty("pickupCode").GetString()!);
    }

    /// <summary>Стан замовлення за даними сервера: Placed, Paid, Ready, Issued, Cancelled.</summary>
    public async Task<string> State(string number) =>
        (await Read(number)).GetProperty("state").GetString()!;

    public void Dispose() => http.Dispose();

    private Task<JsonElement> Read(string number) =>
        http.GetFromJsonAsync<JsonElement>($"/api/orders/{number}?phone={Uri.EscapeDataString(Phone)}");

    private async Task<JsonElement> Post(string address, object body)
    {
        var response = await http.PostAsJsonAsync(address, body);
        response.EnsureSuccessStatusCode();
        var text = await response.Content.ReadAsStringAsync();
        return text == "" ? default : JsonSerializer.Deserialize<JsonElement>(text);
    }
}
