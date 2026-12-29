-- Які запити до бази забирають найбільше. Лічильник веде сама PostgreSQL.
--   docker compose exec db psql -U shop -f /data/queries.sql
-- Обнулити лічильник перед дослідом (після першого запуску цього файлу, бо він створює розширення):
--   docker compose exec db psql -U shop -c "SELECT pg_stat_statements_reset()"
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
SELECT calls AS "разів",
       round(total_exec_time / calls) AS "мс за раз",
       rows / calls AS "рядків за раз",
       round(100 * total_exec_time / sum(total_exec_time) OVER ()) AS "% часу бази",
       left(regexp_replace(query, '\s+', ' ', 'g'), 200) AS "запит"
FROM pg_stat_statements
WHERE dbid = (SELECT oid FROM pg_database WHERE datname = current_database()) AND query ILIKE '%FROM "%'
ORDER BY total_exec_time DESC
LIMIT 5
\gx
