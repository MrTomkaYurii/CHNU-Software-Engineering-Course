-- Обсяг даних як у роботі: 4 000 товарів (НФВ-1) і рік переоцінок раз на два тижні (ФВ-10.2).
-- Можна виконувати повторно. Замовлень і працівників не чіпає.
\set ON_ERROR_STOP on
BEGIN;

INSERT INTO "Products" ("Sku", "Name", "Price")
SELECT 'GEN-' || lpad(n::text, 4, '0'),
       (ARRAY['Чай','Кава','Мед','Горнятко','Шоколад','Печиво','Цукерки','Варення'])[1 + n % 8] || ' ' ||
       (ARRAY['карпатський','гірський','лісовий','домашній','святковий'])[1 + (n / 8) % 5] || ' № ' || n,
       20 + (n * 37 % 480) + 0.50
FROM generate_series(1, 3994) AS n
ON CONFLICT DO NOTHING;

INSERT INTO "Stock" ("StoreId", "Sku", "Left")
SELECT store, "Sku", 1000000 FROM "Products", generate_series(1, 2) AS store
WHERE "Sku" LIKE 'GEN-%'
ON CONFLICT DO NOTHING;

INSERT INTO "PriceHistory" ("Sku", "ChangedAt", "OldPrice", "Manager")
SELECT "Sku", 1767225600000 + half_month * 1209600000::bigint, round("Price" * (70 + half_month) / 100, 2), 'manager1'
FROM "Products", generate_series(0, 25) AS half_month
ON CONFLICT DO NOTHING;

COMMIT;
ANALYZE;
SELECT (SELECT count(*) FROM "Products") AS "товарів", (SELECT count(*) FROM "PriceHistory") AS "записів історії цін";
