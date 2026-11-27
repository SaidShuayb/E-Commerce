-- Audit: bog'lanish - mahsulotlarning L2 -> L1 xaritasi;
-- kategoriyasi yo'q mahsulotlar.

SELECT count(*) AS unmapped_products_cnt
FROM raw.products p
LEFT JOIN raw.category_tree t ON t.l2_id = p.l2_id AND t.valid_from <= (SELECT as_of FROM raw.current_round)
LEFT JOIN raw.categories_l1 c ON c.l1_id = t.l1_id
WHERE c.l1_id IS NULL;
