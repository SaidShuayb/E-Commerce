-- Audit: anomal qiymatlar
-- Qoida: qty > 0, unit_price >= 0; discount_amt <= unit_price * qty
-- Hisobotga: qoida va soni.

SELECT count(*) AS anomaly_cnt
FROM raw.order_items
WHERE qty IS NULL OR qty <= 0
   OR unit_price IS NULL OR unit_price < 0
   OR (discount_amt IS NOT NULL AND discount_amt > unit_price * qty);
