using System.Net.Http.Json;
using System.Text.Json;

namespace Shop.IntegrationTests.Api;

/// <summary>
/// Запити очима зовнішнього клієнта. Тіла складено з анонімних об'єктів, а відповіді читаємо як JSON:
/// якщо в застосунку перейменують поле, тест упаде, як упала б чужа програма.
/// </summary>
public static class Requests
{
    public const string Phone = "+380501234567";
    public const string PhoneInUrl = "%2B380501234567";        // знак + в адресі означає пропуск, тому кодуємо
    private static CancellationToken Ct => TestContext.Current.CancellationToken;

    public static object Order(string sku = "TEA-01", int quantity = 2, string phone = Phone, int storeId = 1) =>
        new { storeId, name = "Олена", phone, email = "olena@example.com", lines = new[] { new { sku, quantity } } };

    /// <summary>Оформлює замовлення й повертає його номер.</summary>
    public static async Task<string> PlaceAsync(this HttpClient http, string sku = "TEA-01", int quantity = 2, int storeId = 1)
    {
        var answer = await http.PostAsJsonAsync("/api/orders", Order(sku, quantity, storeId: storeId), Ct);
        answer.EnsureSuccessStatusCode();
        return (await answer.JsonAsync()).GetProperty("orderNumber").GetString()!;
    }

    /// <summary>Повідомлення банку. Повертає підсумок: Accepted, Rejected, RefundNeeded, Duplicate.</summary>
    public static async Task<string> PayAsync(this HttpClient bank, string orderNumber, decimal amount,
                                              string operationId = "op-1", bool approved = true)
    {
        var answer = await bank.PostAsJsonAsync("/api/payments", new { orderNumber, operationId, amount, approved }, Ct);
        answer.EnsureSuccessStatusCode();
        return (await answer.JsonAsync()).GetProperty("outcome").GetString()!;
    }

    /// <summary>Замовлення таким, яким його бачить покупець.</summary>
    public static Task<JsonElement> OrderAsync(this HttpClient http, string number) =>
        http.GetFromJsonAsync<JsonElement>($"/api/orders/{number}?phone={PhoneInUrl}", Ct);

    public static Task<JsonElement> JsonAsync(this HttpResponseMessage answer) =>
        answer.Content.ReadFromJsonAsync<JsonElement>(Ct);

    public static string? Text(this JsonElement json, string property) => json.GetProperty(property).GetString();
}
