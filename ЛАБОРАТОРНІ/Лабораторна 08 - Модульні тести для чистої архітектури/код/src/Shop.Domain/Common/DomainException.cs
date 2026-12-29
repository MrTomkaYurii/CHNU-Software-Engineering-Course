namespace Shop.Domain.Common;

/// <summary>Порушено правило предметної області. API перетворює на 409 Conflict.</summary>
public class DomainException(string message) : Exception(message);
