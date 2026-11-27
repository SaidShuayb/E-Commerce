-- Marts: haftalik vitrina - sandbox.g8_weekly_cat (hafta x L1 kategoriya)
-- Hafta: Asia/Tashkent, hafta bo'sishi Dushanba.

CREATE OR REPLACE VIEW sandbox.g8_weekly_cat AS
SELECT
    date_trunc('week', order_date) AS week_start,
    category_id,
    SUM(gmv_uzs) AS gmv_uzs,
    SUM(orders_cnt) AS orders_cnt
FROM sandbox.g8_daily_cat
GROUP BY 1, 2;
