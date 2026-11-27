-- Audit: bo'shliqlar / kalendar va kundalik ma'lumot to'ldirishi
-- Eslatma: raw.marketing_spend_daily va raw.web_traffic_daily jadvalari bazada yo'q;
-- marketing ma'lumotlari raw.marketing_calendar, kunlik kurslar raw.fx_rates kabi jadvallarda.

SELECT min(rate_date) AS first_rate, max(rate_date) AS last_rate, count(*) AS n_days
FROM raw.fx_rates;

SELECT campaign_id, campaign_name, l1_id, start_date, end_date, discount_depth, announced_at
FROM raw.marketing_calendar
ORDER BY start_date, campaign_id;
