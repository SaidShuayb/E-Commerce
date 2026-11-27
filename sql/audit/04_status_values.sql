-- Audit: statuslar
-- Qaror: Faqat cancelled chiqariladi, boshqalar TZ bo'yicha qoladi.

SELECT status, count(*) AS cnt
FROM raw.orders
GROUP BY status
ORDER BY cnt DESC;
