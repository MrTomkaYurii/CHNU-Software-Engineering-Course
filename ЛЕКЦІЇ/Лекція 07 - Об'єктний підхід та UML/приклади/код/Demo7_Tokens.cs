namespace Lecture07;

/// <summary>Маркери: з'єднання чекає на всі гілки, злиття пропускає кожну.</summary>
static class Demo7
{
    static async Task<string> Work(string name, int ms) { await Task.Delay(ms); Console.WriteLine($"   {ms,4} мс: {name}"); return name; }

    public static void Run()
    {
        Console.WriteLine("розділення + з'єднання (риска й риска):");
        Task.WhenAll(Work("код надіслано", 100), Work("товар зібрано", 300)).Wait();
        Console.WriteLine("   готовність повідомлено 1 раз");

        Console.WriteLine("розділення + злиття (риска й ромб, помилка 10):");
        int notified = 0;
        async Task Branch(string n, int ms) { await Work(n, ms); Interlocked.Increment(ref notified); Console.WriteLine("   готовність повідомлено"); }
        Task.WhenAll(Branch("код надіслано", 100), Branch("товар зібрано", 300)).Wait();
        Console.WriteLine($"   разом повідомлень: {notified}");
    }
}
