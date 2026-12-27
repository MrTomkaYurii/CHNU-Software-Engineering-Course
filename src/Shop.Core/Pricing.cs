namespace Shop.Core;

/// Ціна замовлення: знижка за кількість, далі безкоштовна доставка від тисячі гривень.
public static class Pricing
{
    public const decimal Delivery = 80, FreeDeliveryFrom = 1000;

    public static decimal Discount(int quantity) => quantity switch
    {
        <= 0 => throw new ArgumentOutOfRangeException(nameof(quantity), "Кількість має бути додатною"),
        >= 10 => 0.10m,
        >= 5 => 0.05m,
        _ => 0
    };

    public static decimal Total(decimal price, int quantity)
    {
        var goods = decimal.Round(price * quantity * (1 - Discount(quantity)), 2);
        return goods >= FreeDeliveryFrom ? goods : goods + Delivery;
    }
}
