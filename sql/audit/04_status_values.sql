-- Audit: statuslar
-- raw.orders da status bo'lmagan; status raw.order_status_events da (order_id, status, event_at).
-- Qaror: Faqat cancelled chiqariladi, boshqalar TZ bo'yicha qoladi.

SELECT status, count(*) AS n_events, count(DISTINCT order_id) AS n_orders
FROM raw.order_status_events
GROUP BY status
ORDER BY status;

-- Cancel buyurtmalari (status = 'cancelled' bo'lgan o'zlashtirilgan holat)
SELECT o.order_id, o.created_at, e.status, e.event_at
FROM raw.orders o
JOIN raw.order_status_events e ON e.order_id = o.order_id
WHERE e.status = 'cancelled'
ORDER BY o.created_at DESC
LIMIT 100;
