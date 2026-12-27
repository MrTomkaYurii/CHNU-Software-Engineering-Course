using System.Collections.Concurrent;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Data.Sqlite;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Time.Testing;
using Shop.Application.Abstractions;
using Shop.Domain.Common;
using Shop.Domain.Orders;

namespace Shop.IntegrationTests.Api;

/// <summary>
/// Увесь застосунок у пам'яті. Справжні: маршрути, права, JSON, конвеєр MediatR, Entity Framework, SQL.
/// Замінено те, що нам не належить або не слухається: банк, пошту, годинник.
/// </summary>
public sealed class ShopApp : WebApplicationFactory<Program>
{
    public const string Password = "Shop-2026";
    public const string BankKey = "key-for-tests";

    // База в пам'яті живе, доки до неї відкрито хоч одне з'єднання. Ці два тримаємо самі.
    private readonly SqliteConnection live = new($"Data Source=shop-{Guid.NewGuid():N};Mode=Memory;Cache=Shared");
    private readonly SqliteConnection snapshot = new("Data Source=:memory:");

    public FakeBank Bank { get; } = new();
    public Mailbox Mail { get; } = new();
    public FakeTimeProvider Clock { get; } = new(new DateTimeOffset(2026, 3, 10, 12, 0, 0, TimeSpan.Zero));

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        live.Open();
        snapshot.Open();
        builder.UseSetting("Database:Provider", "Sqlite");
        builder.UseSetting("Database:ConnectionString", live.ConnectionString);
        builder.UseSetting("Bank:CallbackKey", BankKey);
        builder.UseSetting("Jwt:Key", "key-for-tests-only-0123456789-0123456789");
        builder.ConfigureTestServices(services =>
        {
            services.RemoveAll<IPaymentGateway>().AddSingleton<IPaymentGateway>(Bank);
            services.RemoveAll<INotifier>().AddSingleton<INotifier>(Mail);
            services.RemoveAll<TimeProvider>().AddSingleton<TimeProvider>(Clock);
            // Строк токена бібліотека звіряє зі справжнім годинником. Змушуємо дивитися на наш.
            services.PostConfigure<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme, options =>
                options.TokenValidationParameters.LifetimeValidator = (from, to, _, _) =>
                    from <= Clock.GetUtcNow().UtcDateTime && Clock.GetUtcNow().UtcDateTime < to);
        });
    }

    protected override IHost CreateHost(IHostBuilder builder)
    {
        var host = base.CreateHost(builder);                   // Program.cs створив таблиці й навчальні дані
        live.BackupDatabase(snapshot);
        return host;
    }

    /// <summary>Повертає базу, банк і пошту до початкового вигляду. Викликають перед кожним тестом.</summary>
    public void Reset()
    {
        _ = Services;                                          // перше звернення запускає застосунок
        snapshot.BackupDatabase(live);
        Bank.Reset();
        Mail.Reset();
    }

    /// <summary>Клієнт працівника: справжній вхід, справжній токен.</summary>
    public async Task<HttpClient> SignInAsync(string login)
    {
        var http = CreateClient();
        var answer = await http.PostAsJsonAsync("/api/auth/login", new { login, password = Password });
        answer.EnsureSuccessStatusCode();
        var token = (await answer.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("token").GetString();
        http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
        return http;
    }

    /// <summary>Клієнт від імені банку.</summary>
    public HttpClient CreateBankClient()
    {
        var http = CreateClient();
        http.DefaultRequestHeaders.Add("X-Bank-Key", BankKey);
        return http;
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        if (!disposing)
            return;
        live.Dispose();
        snapshot.Dispose();
    }
}

/// <summary>Підробка банку: пам'ятає повернення, на вимогу мовчить або ламається.</summary>
public sealed class FakeBank : IPaymentGateway
{
    public Exception? Failure { get; set; }
    public ConcurrentQueue<(string Operation, decimal Amount)> Refunds { get; } = [];

    public Task<string> StartAsync(string orderNumber, Money amount, CancellationToken ct) =>
        Failure is null
            ? Task.FromResult($"https://bank.invalid/{orderNumber}")
            : Task.FromException<string>(Failure);

    public Task RefundAsync(string operationId, Money amount, CancellationToken ct)
    {
        Refunds.Enqueue((operationId, amount.Amount));
        return Task.CompletedTask;
    }

    public void Reset() { Failure = null; Refunds.Clear(); }
}

/// <summary>Поштова скринька замість справжньої пошти.</summary>
public sealed class Mailbox : INotifier
{
    public ConcurrentQueue<(string To, string Text)> Letters { get; } = [];

    public Task SendAsync(Recipient to, string text, CancellationToken ct)
    {
        Letters.Enqueue((to.Email, text));
        return Task.CompletedTask;
    }

    public void Reset() => Letters.Clear();
}
