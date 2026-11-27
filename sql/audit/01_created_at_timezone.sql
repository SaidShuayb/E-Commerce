-- Audit: created_at (timestamptz) TZ tekshiruvi
-- Qaror: hamma joyda AT TIME ZONE 'Asia/Tashkent'; yarim tunga yaqin buyurtmalar
-- noto'g'ri haftaga tushmasin.

SELECT
    count(*) AS total_rows,
    count(*) FILTER (WHERE created_at IS NULL) AS null_created_at_cnt,
    count(*) FILTER (WHERE date_trunc('day', created_at AT TIME ZONE 'Asia/Tashkent') < date_trunc('day', created_at AT TIME ZONE 'UTC')) AS tz_boundary_rows
FROM raw.orders;
