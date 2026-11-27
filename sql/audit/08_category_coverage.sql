-- Audit: oxirgi tekshiruv - tarix 195 ta to'liq haftani (2023-01-02 .. 2026-09-27)
-- qamrashi kerak; vitrinada har kategoriya uchun shuncha hafta qatori bo'lsin
-- (sotuv bo'lmagan haftalar 0 bilan to'ldirilsin).

WITH weeks AS (
    SELECT generate_series('2023-01-02'::date, '2026-09-27'::date, interval '1 week') AS week_start
)
SELECT c.category_id, count(w.week_start) AS week_rows_expected
FROM raw.categories c
CROSS JOIN weeks w
LEFT JOIN sandbox.g8_weekly_cat g
       ON g.category_id = c.category_id AND g.week_start = w.week_start
GROUP BY c.category_id
ORDER BY c.category_id;
