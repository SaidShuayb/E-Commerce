-- Audit: bog'lanish - mahsulotlarning L2 -> L1 xaritasi;
-- kategoriyasi yo'q mahsulotlar.

SELECT count(*) AS unmapped_products_cnt
FROM raw.products p
LEFT JOIN raw.categories c ON c.category_id = p.category_id
WHERE c.category_id IS NULL;
