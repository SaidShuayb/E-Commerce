-- Audit: oxirgi tekshiruv - test davrida (current round) har kategoriya uchun
-- hafta qatorlari bo'lishi kerak (sotuv bo'lmagan haftalar 0 bilan to'ldirilsin).

WITH expected AS (
    SELECT c.l1_id, w::date AS week_start
    FROM raw.categories_l1 c
    CROSS JOIN generate_series(2026, 7, 20, 2026, 9, 13 - 6, interval '7 days') AS w
    WHERE c.launch_date <= w::date
)
SELECT e.l1_id, e.week_start, CASE WHEN k.l1_id IS NOT NULL THEN 1 ELSE 0 END AS has_key
FROM expected e
LEFT JOIN raw.test_keys k ON k.l1_id = e.l1_id AND k.week_start = e.week_start
ORDER BY e.l1_id, e.week_start;
