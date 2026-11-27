"""EDA: haftalik GMV / buyurtmalar, trend, kategoriya ulushi, kampaniya uplift'i."""

from pathlib import Path

import pandas as pd

DATA_RAW = Path("/Users/hp/Desktop/T2-gmv-forecast/data/raw")


def load(t: str) -> pd.DataFrame:
    return pd.read_csv(DATA_RAW / f"{t}.csv.gz", low_memory=False)


def weekly_gmv_per_l1() -> pd.DataFrame:
    orders = load("orders")
    items = load("order_items")
    products = load("products")
    tree = load("category_tree")
    cat_l1 = load("categories_l1")
    ev = load("order_status_events").sort_values("event_at").groupby("order_id")["status"].last().reset_index()

    orders = orders.merge(ev, on="order_id", how="left")
    orders = orders[~orders["status"].isna() | (orders["status"] != "cancelled")]
    orders = orders[orders["status"] != "cancelled"]
    orders["created_at"] = pd.to_datetime(orders["created_at"])
    orders["day"] = orders["created_at"].dt.tz_convert("Asia/Tashkent").dt.normalize()
    orders["week_start"] = orders["day"].dt.to_period("W").apply(lambda p: p.start_time)

    items = items.merge(products, on="product_id", how="left")
    items = items.merge(tree, on="l2_id", how="left")
    items = items[items["l1_id"].notna()]
    items = items.merge(orders[["order_id", "week_start"]], on="order_id", how="left")
    items["gmv"] = items["qty"] * items["unit_price"] - items["discount_amount"]

    g = items.groupby(["week_start", "l1_id"])["gmv"].sum().reset_index().rename(columns={"gmv": "gmv_uzs"})
    o = (
        orders.merge(items[["order_id", "l1_id"]], on="order_id")
        .groupby(["week_start", "l1_id"])["order_id"]
        .nunique()
        .reset_index(name="orders_cnt")
    )
    g = g.merge(o, on=["week_start", "l1_id"], how="left").fillna({"orders_cnt": 0})
    g = g.merge(cat_l1, on="l1_id", how="left")
    g["week_start"] = g["week_start"].dt.to_period("W").apply(lambda p: p.start_time).dt.date
    return g.sort_values(["l1_id", "week_start"]).reset_index(drop=True)


def main():
    g = weekly_gmv_per_l1()
    print(g.head())
    print("RANGES:", g["week_start"].min(), g["week_start"].max(), g["week_start"].nunique())
    print("TOTAL GMV:", g["gmv_uzs"].sum(), "TOTAL ORDERS:", g["orders_cnt"].sum())
    g.to_csv("/Users/hp/Desktop/T2-gmv-forecast/reports/eda_weekly_gmv.csv", index=False)


if __name__ == "__main__":
    main()
