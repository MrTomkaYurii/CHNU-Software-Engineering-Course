namespace Shop.Application.Common;

/// <summary>Потрібного запису немає. API перетворює на 404.</summary>
public class NotFoundException(string what, string key) : Exception($"{what} «{key}» не знайдено");

/// <summary>Запис щойно змінив хтось інший. API перетворює на 409.</summary>
public class ConcurrencyException(Exception? inner = null)
    : Exception("Дані щойно змінив хтось інший, спробуйте ще раз", inner);
