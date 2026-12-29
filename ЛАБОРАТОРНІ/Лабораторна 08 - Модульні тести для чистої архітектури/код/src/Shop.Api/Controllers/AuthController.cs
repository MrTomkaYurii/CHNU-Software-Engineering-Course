using MediatR;
using Microsoft.AspNetCore.Mvc;
using Shop.Application.Staff;
using Shop.Domain.Staff;

namespace Shop.Api.Controllers;

public sealed record TokenResponse(string Token);

[ApiController]
[Route("api/auth")]
public sealed class AuthController(ISender sender) : ControllerBase
{
    [HttpPost("login")]
    [ProducesResponseType<TokenResponse>(200)]
    [ProducesResponseType(400)]
    [ProducesResponseType(401)]
    [ProducesResponseType(423)]
    public async Task<IActionResult> Login(SignInCommand command, CancellationToken ct)
    {
        var result = await sender.Send(command, ct);
        return result.Outcome switch
        {
            SignInOutcome.Success => Ok(new TokenResponse(result.Token!)),
            SignInOutcome.Locked => Problem("Забагато хибних спроб. Зачекайте 15 хвилин", statusCode: 423),
            _ => Problem("Хибний логін або пароль", statusCode: 401)
        };
    }
}
