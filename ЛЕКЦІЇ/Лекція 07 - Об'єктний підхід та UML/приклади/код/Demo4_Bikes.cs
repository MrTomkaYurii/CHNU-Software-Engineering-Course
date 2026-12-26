namespace Lecture07;

public enum BikeState { Free, Riding, Repair }

public class Bike(string number)
{
    public string Number { get; } = number;
    public BikeState State { get; private set; } = BikeState.Free;
    public void Release() { if (State != BikeState.Free) throw new InvalidOperationException($"Велосипед {Number}: стан {State}"); State = BikeState.Riding; }
    public void Accept() { if (State != BikeState.Riding) throw new InvalidOperationException($"Велосипед {Number}: стан {State}"); State = BikeState.Free; }
}
public class ElectricBike(string number, int charge) : Bike(number) { public int Charge { get; } = charge; }

public class Dock(int number)
{
    public int Number { get; } = number;
    public Bike? Bike { get; private set; }                      // 0..1
    public bool IsFree => Bike is null;
    public void Put(Bike b) { if (!IsFree) throw new InvalidOperationException("Замок зайнято"); Bike = b; }
    public Bike Take() { var b = Bike ?? throw new InvalidOperationException("Замок порожній"); Bike = null; return b; }
}

public class Station
{
    private readonly List<Dock> docks;                           // композиція: замки створює станція
    public string Address { get; }
    public Station(string address, int size)
    {
        if (size is < 1 or > 40) throw new ArgumentOutOfRangeException(nameof(size), "Замків має бути 1..40");
        Address = address;
        docks = Enumerable.Range(1, size).Select(i => new Dock(i)).ToList();
    }
    public int FreePlaces => docks.Count(d => d.IsFree);
    public void Install(Bike b) => FreeDock().Put(b);
    public Bike Release()
    {
        var dock = docks.FirstOrDefault(d => d.Bike?.State == BikeState.Free) ?? throw new InvalidOperationException($"{Address}: велосипедів немає");
        dock.Bike!.Release();
        return dock.Take();
    }
    public void Accept(Bike b) { var dock = FreeDock(); b.Accept(); dock.Put(b); }
    private Dock FreeDock() => docks.FirstOrDefault(d => d.IsFree) ?? throw new InvalidOperationException($"{Address}: вільних місць немає");
}

public class User(string phone, decimal balance)
{
    private readonly List<Ride> rides = [];
    public string Phone { get; } = phone;
    public decimal Balance { get; private set; } = balance;
    public IReadOnlyList<Ride> Rides => rides;                   // 0..*
    public Ride Start(Station from, Tariff tariff, DateTime now)
    {
        if (Balance < 0) throw new InvalidOperationException("Баланс від'ємний");
        if (rides.Any(r => r.IsActive)) throw new InvalidOperationException("Поїздка вже триває"); // інваріант з OCL (2.3)
        var ride = new Ride(this, from.Release(), tariff, now);
        rides.Add(ride);
        return ride;
    }
    internal void Charge(decimal sum) => Balance -= sum;
}

public class Ride
{
    private readonly Tariff tariff;
    private readonly DateTime start;
    private DateTime? end;                                       // 0..1
    public User Rider { get; }
    public Bike Bike { get; }
    public bool IsActive => end is null;
    internal Ride(User rider, Bike bike, Tariff tariff, DateTime start) { Rider = rider; Bike = bike; this.tariff = tariff; this.start = start; }

    public decimal Finish(Station at, DateTime now)
    {
        if (end is not null) throw new InvalidOperationException("Поїздку вже завершено");
        if (now < start) throw new ArgumentException("Кінець раніше за початок");
        at.Accept(Bike);                                         // спершу те, що може не вдатися
        end = now;
        decimal sum = Cost();
        Rider.Charge(sum);
        return sum;
    }
    public decimal Cost() => tariff.Cost(Minutes);
    private int Minutes => (int)Math.Ceiling(((end ?? start) - start).TotalMinutes);
}

static class Demo4
{
    static void Try(string what, Action a) { try { a(); Console.WriteLine($"{what}: так"); } catch (Exception e) { Console.WriteLine($"{what}: ні ({e.Message.Split('\n')[0]})"); } }

    public static void Run()
    {
        var t0 = new DateTime(2026, 9, 1, 14, 5, 0);
        var park = new Station("Парк", 3); var depot = new Station("Вокзал", 1);
        park.Install(new Bike("17")); park.Install(new ElectricBike("42", 80)); depot.Install(new Bike("5"));
        var user = new User("067", 200);

        Ride ride = user.Start(park, new PerMinute(3), t0);
        Console.WriteLine($"взято велосипед {ride.Bike.Number}; вільних місць у Парку: {park.FreePlaces}");
        Try("друга поїздка водночас", () => user.Start(park, new Pass(), t0));
        Try("повернути на повний Вокзал", () => ride.Finish(depot, t0.AddMinutes(40)));
        Console.WriteLine($"відмова нічого не зіпсувала: поїздка триває {ride.IsActive}, баланс {user.Balance}");
        Console.WriteLine($"повернуто в Парк, до сплати {ride.Finish(park, t0.AddMinutes(40))} грн, баланс {user.Balance}");
        Try("завершити вдруге", () => ride.Finish(park, t0.AddMinutes(50)));
        Try("станція на 50 замків", () => _ = new Station("Площа", 50));
    }
}
