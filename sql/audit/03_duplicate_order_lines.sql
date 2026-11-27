-- Audit: dublikat buyurtma qatorlari ((order_id, line_no) takrorlanishi)
-- Qaror: Xuddi shunday - olib tashlash yoki birlashtirish.

SELECT order_id, line_no, count(*) AS dup_cnt
FROM raw.order_items
GROUP BY order_id, line_no
HAVING count(*) > 1
ORDER BY dup_cnt DESC, order_id, line_no;
