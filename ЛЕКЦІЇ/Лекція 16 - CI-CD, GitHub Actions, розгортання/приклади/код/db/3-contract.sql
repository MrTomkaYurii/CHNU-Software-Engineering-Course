-- Звузити: лише коли жодної копії версії 1 уже немає.
set lock_timeout = '300ms';   -- не чекати в черзі за замком: за alter table стали б усі нові запити
drop trigger same_phone on orders;
alter table orders alter column customer_phone set not null;
alter table orders drop column phone;
