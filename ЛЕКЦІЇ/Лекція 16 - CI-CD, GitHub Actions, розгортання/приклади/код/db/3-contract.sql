-- Звузити: лише коли жодної копії версії 1 уже немає.
drop trigger same_phone on orders;
alter table orders alter column customer_phone set not null;
alter table orders drop column phone;
