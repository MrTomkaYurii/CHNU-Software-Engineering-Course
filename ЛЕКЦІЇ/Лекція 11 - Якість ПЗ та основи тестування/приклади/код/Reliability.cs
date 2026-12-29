namespace Lecture11;

/// <summary>Показники надійності та дві моделі її зростання (розділ 2).</summary>
static class Reliability
{
    public static double Availability(double mttf, double mttr) => mttf / (mttf + mttr);
    public static double R(double t, double lambda) => Math.Exp(-lambda * t);
    public static double Series(params double[] a) => a.Aggregate(1.0, (p, x) => p * x);
    public static double Parallel(params double[] a) => 1 - a.Aggregate(1.0, (p, x) => p * (1 - x));
    public static double TwoOfThree(double r) => 3 * r * r - 2 * r * r * r;

    // Дні між помилками на етапі розробки NTDS, ВМС США (Джелінські й Моранда, 1972)
    public static readonly double[] Ntds = [9, 12, 11, 4, 7, 2, 5, 8, 5, 7, 1, 6, 1, 9, 4, 1, 3, 3, 6, 1, 11, 33, 7, 91, 2, 1];

    /// <summary>Джелінські–Моранди: оцінка найбільшої правдоподібності для N і φ.</summary>
    public static (double N, double Phi) JelinskiMoranda(double[] x)
    {
        int n = x.Length; double T = x.Sum(), S = 0;
        for (int i = 0; i < n; i++) S += i * x[i];
        double F(double N) { double s = 0; for (int i = 0; i < n; i++) s += 1 / (N - i); return s - n / (N - S / T); }
        double N = Bisect(F, n - 1 + 1e-6, 1e4);
        return (N, n / (N * T - S));
    }
    /// <summary>Гоеля–Окумото: m(t) = a(1 − e^(−bt)).</summary>
    public static (double A, double B) GoelOkumoto(double[] x)
    {
        int n = x.Length; double T = x.Sum(), sum = 0, t = 0;
        foreach (var d in x) { t += d; sum += t; }
        double F(double b) => n / b - sum - n * T * Math.Exp(-b * T) / (1 - Math.Exp(-b * T));
        double B = Bisect(F, 1e-7, 1);
        return (n / (1 - Math.Exp(-B * T)), B);
    }
    static double Bisect(Func<double, double> f, double lo, double hi)
    {
        bool up = f(lo) < 0;
        for (int i = 0; i < 200; i++) { double m = (lo + hi) / 2; if (f(m) < 0 == up) lo = m; else hi = m; }
        return (lo + hi) / 2;
    }

    static TimeSpan Seconds(double hours) => TimeSpan.FromSeconds(Math.Round(hours * 3600));   // до цілої секунди

    public static void Metrics()
    {
        double a = Availability(400, 2);
        Console.WriteLine($"MTTF = 400 год, MTTR = 2 год:  A = {a:P3}, простій за місяць {(1 - a) * 720:F1} год");
        Console.WriteLine($"R(24 год) = {R(24, 1 / 400.0):F4};  R(400 год) = {R(400, 1 / 400.0):F4}  (доживе до свого MTTF лише кожен третій)");
        Console.WriteLine("\nДоступність   простій за рік      за місяць (30 діб)");
        foreach (var x in new[] { .99, .995, .999, .9999, .99999 })
            Console.WriteLine($"{x * 100,8:0.###} %   {Seconds((1 - x) * 8760),-16:d\\ \\д\\ hh\\:mm\\:ss}   {Seconds((1 - x) * 720):hh\\:mm\\:ss}");
        double web = .999, db = .998, bankA = .995;
        Console.WriteLine($"\nСайт, база, банк послідовно:   {Series(web, db, bankA):P2}");
        Console.WriteLine($"Два сервери сайту паралельно:  {Series(Parallel(web, web), db, bankA):P2}   виграш мізерний");
        Console.WriteLine($"Два банки замість одного:      {Series(web, db, Parallel(bankA, bankA)):P2}   виграш там, де найслабше");
    }

    public static void Growth()
    {
        var (N, phi) = JelinskiMoranda(Ntds); var (A, B) = GoelOkumoto(Ntds); double T = Ntds.Sum(); int n = Ntds.Length;
        Console.WriteLine($"Дані NTDS: {n} помилок за {T:F0} днів");
        Console.WriteLine($"Джелінські–Моранди:  N = {N:F1}, φ = {phi:F5};  лишилося близько {N - n:F1}; очікуваний час до наступної {1 / (phi * (N - n)):F0} днів");
        Console.WriteLine($"Гоеля–Окумото:       a = {A:F1}, b = {B:F5};  лишилося близько {A - n:F1}; інтенсивність тепер {A * B * Math.Exp(-B * T):F4} на день");
        Console.WriteLine("\nпісля помилки   днів до неї    MTTF за Джелінські–Морандою");
        foreach (var i in new[] { 1, 5, 10, 15, 20, 22, 24, 25, 26 }) Console.WriteLine($"{i - 1,12}   {Ntds[i - 1],10}    {1 / (phi * (N - i + 1)),10:F1}");
        Console.WriteLine("\nСкільки даних, така й довіра: оцінка N за першими k помилками");
        foreach (var k in new[] { 22, 23, 24, 25, 26 }) { var e = JelinskiMoranda(Ntds[..k]); Console.WriteLine($"  k = {k}:  N = {(e.N > 9000 ? "нескінченність" : e.N.ToString("F1"))}"); }
    }

    public static void Versions()
    {
        const int runs = 2_000_000; const double p = .01; var rnd = new Random(11);
        foreach (var common in new[] { 0.0, .1, .5 })
        {
            int bad = 0;
            for (int i = 0; i < runs; i++)
            {   // частка common усіх помилок є спільною: її зроблять усі троє
                bool shared = rnd.NextDouble() < p * common; int k = 0;
                for (int j = 0; j < 3; j++) if (shared || rnd.NextDouble() < p * (1 - common)) k++;
                if (k >= 2) bad++;
            }
            Console.WriteLine($"спільних помилок {common,4:P0}:  одна версія хибить {p:P2},  голосування трьох {(double)bad / runs:P3},  виграш ×{p / ((double)bad / runs):F0}");
        }
    }
}
