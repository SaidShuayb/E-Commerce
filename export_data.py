import gzip
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

load_dotenv()  # .env dan PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD

OUT = Path("data/raw")
OUT.mkdir(parents=True, exist_ok=True)

TABLES = [
    "orders", "order_items", "products", "categories_l1", "categories_l2", "category_tree",
    "customers", "order_status_events", "marketing_calendar", "holidays", "fx_rates",
    "data_clock", "current_round", "test_keys",
]

conn = psycopg2.connect(connect_timeout=15)  # PG* o'zgaruvchilarni o'zi o'qiydi
conn.set_session(readonly=True)
with conn.cursor() as cur:
    for t in TABLES:
        path = OUT / f"{t}.csv.gz"
        with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
            cur.copy_expert(f"COPY (SELECT * FROM raw.{t}) TO STDOUT WITH CSV HEADER", f)
        cur.execute(f"SELECT count(*) FROM raw.{t}")
        n_db = cur.fetchone()[0]
        with gzip.open(path, "rt", encoding="utf-8") as f:
            n_file = sum(1 for _ in f) - 1  # sarlavhasiz (matn ichida qator uzilishi bo'lsa farq chiqishi mumkin)
        print(f"{t}: bazada {n_db}, faylda {n_file}, {path.stat().st_size/1e6:.1f} MB")
conn.close()
