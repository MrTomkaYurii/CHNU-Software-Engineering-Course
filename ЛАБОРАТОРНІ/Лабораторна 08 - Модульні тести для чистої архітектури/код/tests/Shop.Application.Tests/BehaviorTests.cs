using FluentValidation;
using MediatR;
using Microsoft.Extensions.Logging.Testing;
using Microsoft.Extensions.Time.Testing;
using Shop.Application.Common;

namespace Shop.Application.Tests;

public class BehaviorTests
{
    public sealed record Ping(string Text) : IRequest<string>;

    private sealed class PingValidator : AbstractValidator<Ping>
    {
        public PingValidator() => RuleFor(p => p.Text).NotEmpty();
    }

    [Fact]
    public async Task Validation_WrongRequest_DoesNotCallHandler()
    {
        var called = false;
        var sut = new ValidationBehavior<Ping, string>([new PingValidator()]);

        var act = () => sut.Handle(new Ping(""), Next, CancellationToken.None);

        await act.Should().ThrowAsync<ValidationException>();
        called.Should().BeFalse();

        Task<string> Next(CancellationToken ct)
        {
            called = true;
            return Task.FromResult("pong");
        }
    }

    [Fact]
    public async Task Validation_CorrectRequest_ReturnsHandlerAnswer()
    {
        var sut = new ValidationBehavior<Ping, string>([new PingValidator()]);

        var answer = await sut.Handle(
            new Ping("hi"), _ => Task.FromResult("pong"), CancellationToken.None);

        answer.Should().Be("pong");
    }

    [Theory]
    [InlineData(500, 0)]
    [InlineData(501, 1)]
    public async Task SlowRequest_AroundLimit_WritesWarningOnlyAbove(
        int milliseconds, int warnings)
    {
        var clock = new FakeTimeProvider();
        var logger = new FakeLogger<SlowRequestBehavior<Ping, string>>();
        var sut = new SlowRequestBehavior<Ping, string>(clock, logger);

        await sut.Handle(new Ping("hi"), _ =>
        {
            clock.Advance(TimeSpan.FromMilliseconds(milliseconds));  // «робота» обробника
            return Task.FromResult("pong");
        }, CancellationToken.None);

        logger.Collector.Count.Should().Be(warnings);
    }
}
