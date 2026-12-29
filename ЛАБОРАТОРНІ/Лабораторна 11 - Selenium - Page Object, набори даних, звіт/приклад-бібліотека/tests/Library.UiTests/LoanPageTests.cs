using Library.UiTests.Pages;

namespace Library.UiTests;

public class LoanPageTests(LibraryServer server) : UiTest(server)
{
    [Fact]
    public void Lend_NamedBook_AppearsInTheList()
    {
        var page = LoanPage.Open(Driver, Url).Lend("Кобзар");

        page.Loans.Should().ContainSingle().Which.Should().StartWith("Кобзар до ");
        page.Message.Should().BeEmpty();
    }

    [Theory]
    [InlineData("")]
    [InlineData("   ")]
    public void Lend_NoName_ExplainsAndAddsNothing(string book)
    {
        var page = LoanPage.Open(Driver, Url).LendRefused(book);

        page.Message.Should().Be("Вкажіть назву книжки");
        page.Loans.Should().BeEmpty();
    }
}
