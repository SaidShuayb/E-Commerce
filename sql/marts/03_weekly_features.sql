-- Marts: feature uchun haftalik jadval (trend / kalendar / kampaniya / marketing)

CREATE OR REPLACE VIEW sandbox.g8_weekly_features AS
SELECT
    g.week_start,
    g.category_id,
    g.gmv_uzs,
    g.orders_cnt,
    c.category_age_weeks,
    c.category_share
FROM sandbox.g8_weekly_cat g
JOIN raw.categories c ON c.category_id = g.category_id;
