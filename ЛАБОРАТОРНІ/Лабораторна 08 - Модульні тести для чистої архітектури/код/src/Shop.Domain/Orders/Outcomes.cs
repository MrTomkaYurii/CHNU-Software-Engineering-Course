namespace Shop.Domain.Orders;

public enum OrderState { Placed, Paid, Ready, Issued, Cancelled, Returned }

/// <summary>Чотири виходи з повідомлення банку (лекція 8, альтернативи 5а, 5г, 5ґ).</summary>
public enum PaymentOutcome { Accepted, Rejected, Duplicate, RefundNeeded }

public enum CancelOutcome { Cancelled, AlreadyCancelled, Rejected }

/// <summary>Підсумок скасування. Refund заповнено, якщо кошти треба повернути (ФВ-7.2).</summary>
public sealed record CancelResult(CancelOutcome Outcome, Payment? Refund = null);

public enum IssueOutcome { Issued, WrongStore, NotReady, AlreadyIssued, WrongCode, CodeLocked }
