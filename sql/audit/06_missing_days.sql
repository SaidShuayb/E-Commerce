-- Audit: bo'shliqlar - marketing_spend_daily va web_traffic_daily da yo'q kunlar
-- Qaror: To'ldirish usuli va sababi.

SELECT d.day, d.spend, d.sessions
FROM generate_series('2023-01-02'::date, '2026-09-27'::date, interval '1 day') AS d(day)
LEFT JOIN raw.marketing_spend_daily m ON m.day = d.day
LEFT JOIN raw.web_traffic_daily w ON w.day = d.day
WHERE m.day IS NULL OR w.day IS NULL
ORDER BY d.day;
