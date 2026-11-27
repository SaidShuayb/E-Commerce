-- Audit: dublikat buyurtmalar (order_id takrorlanishi)
-- Qaror: Takrorlanganini olib tashlash yoki birlashtirish, sonini yozish.

SELECT order_id, count(*) AS dup_cnt
FROM raw.orders
GROUP BY order_id
HAVING count(*) > 1
ORDER BY dup_cnt DESC, order_id;
