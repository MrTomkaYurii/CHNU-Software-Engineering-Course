-- Розширити: новий стовпець необов'язковий, тригер тримає обидва однаковими, хоч яка версія пише.
set lock_timeout = '300ms';   -- не чекати в черзі за замком: за alter table стали б усі нові запити
alter table orders add column customer_phone text;
alter table orders alter column phone drop not null;
create or replace function same_phone() returns trigger language plpgsql as $$
begin
  if tg_op = 'UPDATE' and new.phone is distinct from old.phone then new.customer_phone := new.phone;
  elsif tg_op = 'UPDATE' and new.customer_phone is distinct from old.customer_phone then new.phone := new.customer_phone;
  end if;
  new.customer_phone := coalesce(new.customer_phone, new.phone);
  new.phone := coalesce(new.phone, new.customer_phone);
  return new;
end $$;
create trigger same_phone before insert or update on orders for each row execute function same_phone();
