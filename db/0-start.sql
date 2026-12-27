-- Схема, з якою працює версія 1. Задача: перейменувати стовпець phone на customer_phone без зупинки.
drop table if exists orders;
create table orders(id serial primary key, phone text not null, sku text not null);
insert into orders(phone, sku) select '+38050' || lpad(n::text, 7, '0'), 'TEA' from generate_series(1, 100000) n;
