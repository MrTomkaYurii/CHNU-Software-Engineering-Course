namespace Lecture07;

static class Demo3
{
    class Rectangle { public virtual int Width { get; set; } public virtual int Height { get; set; } }
    class Square : Rectangle
    {
        public override int Width { get => base.Width; set => base.Width = base.Height = value; }
        public override int Height { get => base.Height; set => base.Width = base.Height = value; }
    }

    /// <summary>Клієнт знає лише Rectangle: ширина й висота незалежні.</summary>
    static void Client(Rectangle r)
    {
        r.Width = 5; r.Height = 4;
        int area = r.Width * r.Height;
        Console.WriteLine($"{r.GetType().Name,-10} площа {area}, очікували 20: {(area == 20 ? "контракт виконано" : "КОНТРАКТ ПОРУШЕНО")}");
    }

    public static void Run()
    {
        Client(new Rectangle());
        Client(new Square());

        // Те саме в стандартній бібліотеці: масив каже, що він IList, але додавати не вміє.
        IList<int> list = new int[] { 1, 2, 3 };
        try { list.Add(4); }
        catch (NotSupportedException e) { Console.WriteLine($"int[] як IList<int>: Add кинув {e.GetType().Name}"); }
    }
}
