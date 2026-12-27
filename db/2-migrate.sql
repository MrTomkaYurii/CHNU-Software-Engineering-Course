-- Перенести старі рядки частинами: одна велика команда тримала б замки на всіх рядках одразу.
do $$
declare changed int;
begin
  loop
    update orders set customer_phone = phone
     where id in (select id from orders where customer_phone is null limit 10000);
    get diagnostics changed = row_count;
    exit when changed = 0;
    commit;
  end loop;
end $$;
