using Orders.Bll;

namespace Orders.UnitTests.Bll;

public class ArchitectureTests
{
    /// <summary>Правила не знають ні про базу, ні про HTTP.</summary>
    [Fact]
    public void Rules_DoNotReferenceOuterLayers()
    {
        var names = typeof(Order).Assembly.GetReferencedAssemblies().Select(a => a.Name!);
        Assert.DoesNotContain(names, n => n.StartsWith("Orders.") || n.Contains("EntityFramework") || n.Contains("AspNetCore"));
    }
}
