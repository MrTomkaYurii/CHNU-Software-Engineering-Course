namespace Shop.Domain.Orders;

/// <summary>Одержувач. Об'єкт-значення: порівнюється за вмістом і не змінюється.</summary>
public sealed record Recipient(string Name, PhoneNumber Phone, string Email);
