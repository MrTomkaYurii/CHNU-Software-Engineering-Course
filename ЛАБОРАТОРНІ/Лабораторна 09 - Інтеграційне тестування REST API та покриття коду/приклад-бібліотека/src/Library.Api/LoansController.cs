using Library.Application;
using Microsoft.AspNetCore.Mvc;

namespace Library.Api;

public sealed record StartLoanRequest(string Book);

[ApiController]
[Route("api/loans")]
public sealed class LoansController(LoanService loans) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Start(StartLoanRequest request, CancellationToken ct)
    {
        var loan = await loans.StartAsync(request.Book, ct);
        return CreatedAtAction(nameof(Get), new { id = loan.Id }, loan);
    }

    [HttpGet("{id:guid}")]
    public async Task<IActionResult> Get(Guid id, CancellationToken ct) =>
        await loans.FindAsync(id, ct) is { } loan ? Ok(loan) : NotFound();
}
