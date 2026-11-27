-- Marts: kunlik vitrina - sandbox.g8_daily_cat (kun x L1 kategoriya)
-- TZ: Asia/Tashkent; cancelled chiqarilgan; GMV = barcha qatorlar (qty*price - discount),
-- orders_cnt = buyurtma kategoriyasi line_no = 1.

CREATE OR REPLACE VIEW sandbox.g8_daily_cat AS
WITH order_category AS (
    SELECT DISTINCT
        o.order_id,
        date_trunc('day', o.created_at AT TIME ZONE 'Asia/Tashkent') AS order_date,
        p.category_id AS category_id
    FROM raw.orders o
    JOIN raw.order_items oi ON oi.order_id = o.order_id
    JOIN raw.products p ON p.product_id = oi.product_id AND oi.line_no = 1
    WHERE o.status <> 'cancelled'
),
line_gmv AS (
    SELECT
        date_trunc('day', o.created_at AT TIME ZONE 'Asia/Tashkent') AS order_date,
        p.category_id AS category_id,
        SUM(oi.qty * oi.unit_price - COALESCE(oi.discount_amt, 0)) AS gmv_uzs
    FROM raw.orders o
    JOIN raw.order_items oi ON oi.order_id = o.order_id
    JOIN raw.products p ON p.product_id = oi.product_id
    WHERE o.status <> 'cancelled'
    GROUP BY 1, 2
)
SELECT
    oc.order_date,
    oc.category_id,
    COALESCE(lg.gmv_uzs, 0) AS gmv_uzs,
    COUNT(DISTINCT oc.order_id) AS orders_cnt
FROM order_category oc
LEFT JOIN line_gmv lg
       ON lg.order_date = oc.order_date AND lg.category_id = oc.category_id
GROUP BY oc.order_date, oc.category_id, lg.gmv_uzs;
