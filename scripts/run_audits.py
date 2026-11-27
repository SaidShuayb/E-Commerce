"""Audit so'rovlarini ishga tushirib, natijalarni reports/audit/ ga saqlaydi."""

import json
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

load_dotenv("/Users/hp/Desktop/T2-gmv-forecast/.env")
OUT = Path("/Users/hp/Desktop/T2-gmv-forecast/reports/audit")
OUT.mkdir(parents=True, exist_ok=True)

AUDITS = {
    "01_created_at_timezone": """
        SELECT count(*) AS total_rows,
               count(*) FILTER (WHERE created_at IS NULL) AS null_created_at_cnt
        FROM raw.orders
    """,
    "02_duplicate_orders": """
        SELECT order_id, count(*) AS dup_cnt
        FROM raw.orders GROUP BY order_id HAVING count(*) > 1 ORDER BY dup_cnt DESC, order_id
    """,
    "03_duplicate_order_lines": """
        SELECT order_id, line_no, count(*) AS dup_cnt
        FROM raw.order_items GROUP BY order_id, line_no HAVING count(*) > 1 ORDER BY dup_cnt DESC, order_id, line_no
    """,
    "04_status_values": """
        SELECT status, count(*) AS n_events, count(DISTINCT order_id) AS n_orders
        FROM raw.order_status_events GROUP BY status ORDER BY status
    """,
    "05_anomaly_values": """
        SELECT count(*) AS anomaly_cnt
        FROM raw.order_items
        WHERE qty IS NULL OR qty <= 0 OR unit_price IS NULL OR unit_price < 0
           OR (discount_amount IS NOT NULL AND discount_amount > unit_price * qty)
    """,
    "06_missing_days": """
        SELECT min(rate_date) AS first_rate, max(rate_date) AS last_rate, count(*) AS n_days FROM raw.fx_rates
    """,
    "07_category_mapping": """
        SELECT count(*) AS unmapped_products_cnt
        FROM raw.products p
        LEFT JOIN raw.category_tree t ON t.l2_id = p.l2_id AND t.valid_from <= (SELECT as_of FROM raw.current_round)
        LEFT JOIN raw.categories_l1 c ON c.l1_id = t.l1_id
        WHERE c.l1_id IS NULL
    """,
}

QUERIES = dict(AUDITS)

QUERY_08 = """
WITH expected AS (
    SELECT c.l1_id, w::date AS week_start
    FROM raw.categories_l1 c
    CROSS JOIN generate_series('2026-07-20'::date, '2026-09-07'::date, interval '7 days') AS w
    WHERE c.launch_date <= w::date
)
SELECT e.l1_id, e.week_start, CASE WHEN k.l1_id IS NOT NULL THEN 1 ELSE 0 END AS has_key
FROM expected e
LEFT JOIN raw.test_keys k ON k.l1_id = e.l1_id AND k.week_start = e.week_start
ORDER BY e.l1_id, e.week_start
"""

QUERY_09_CANCEL_LAG = """
SELECT count(*) AS cancelled_orders
FROM raw.orders o
JOIN raw.order_status_events e ON e.order_id = o.order_id AND e.status = 'cancelled'
"""


def main():
    conn = psycopg2.connect(connect_timeout=15)
    conn.autocommit = True
    with conn.cursor() as cur:
        for name, q in QUERIES.items():
            cur.execute(q)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            key = f"{name}.json"
            (OUT / key).write_text(json.dumps({"query": q, "columns": cols, "rows": [list(r) for r in rows]}, default=str, indent=2), encoding="utf-8")
            print(name, "rows:", len(rows))
        cur.execute(QUERY_08)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        (OUT / "08_category_coverage.json").write_text(json.dumps({"query": QUERY_08, "columns": cols, "rows": [list(r) for r in rows]}, default=str, indent=2), encoding="utf-8")
        print("08_category_coverage rows:", len(rows))
        cur.execute(QUERY_9_CANCEL_LAG)
        (OUT / "09_cancel_lag.json").write_text(json.dumps({"query": QUERY_9_CANCEL_LAG, "columns": [d[0] for d in cur.description], "rows": [list(cur.fetchone())]}, default=str, indent=2), encoding="utf-8")
        print("09_cancel_lag rows:", 1)
    conn.close()


if __name__ == "__main__":
    main()
