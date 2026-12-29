namespace Shop.Data;

using Shop.Orders;

/// <summary>Читає таблицю вихідних подій і доставляє їх отримувачам. Гарантія: щонайменше один раз.</summary>
public class OutboxRelay(Database db, IReadOnlyList<IEventHandler> handlers)
{
    /// <summary>Для демонстрації: збій після доставлення, але до позначки «надіслано».</summary>
    public bool CrashBeforeMark { get; set; }

    public int RunOnce()
    {
        List<OutboxRow> batch; int sent = 0;
        lock (db.Gate) batch = [.. db.Outbox.Where(r => !r.Sent)];
        foreach (var row in batch)
        {
            row.Attempts++; bool all = true;
            foreach (var h in handlers)
                try { h.Handle(row.Body); } catch (Exception x) when (x is IOException or TimeoutException) { all = false; }       // один отримувач не затримує решту
            if (!all) continue;                                                        // лишиться в таблиці до наступного разу
            if (CrashBeforeMark) { CrashBeforeMark = false; return sent; }
            lock (db.Gate) row.Sent = true;
            sent++;
        }
        return sent;
    }
}
