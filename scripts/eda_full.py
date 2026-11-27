"""EDA to'liq: o'sish, ulushlar, mavsumiylik, kampaniya uplift'i, AOV."""

import json

import pandas as pd

import importlib.util

_spec = importlib.util.spec_from_file_location("eda_mod", "/Users/hp/Desktop/T2-gmv-forecast/scripts/eda.py")
_eda_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eda_mod)
weekly_gmv_per_l1 = _eda_mod.weekly_gmv_per_l1


OUT = "/Users/hp/Desktop/T2-gmv-forecast/reports/eda_full.json"


def main():
    g = weekly_gmv_per_l1()
    g["week_start"] = pd.to_datetime(g["week_start"])
    g["gmv_uzs"] = g["gmv_uzs"].astype(float)
    g["orders_cnt"] = g["orders_cnt"].astype(float)

    total_gmv = float(g["gmv_uzs"].sum())
    total_orders = float(g["orders_cnt"].sum())
    print("TOTAL GMV", total_gmv, "TOTAL ORDERS", total_orders)

    yearly = g.groupby(g["week_start"].dt.year)["gmv_uzs"].sum()
    print("YEARLY GMV:", yearly.to_dict())

    # kategoriya ulushi (umumiy davr)
    share = g.groupby("l1_id")["gmv_uzs"].sum().sort_values(ascending=False)
    print("CATEGORY SHARE:", {int(k): float(v) for k, v in share.items()})

    # mavsumiylik: hafta raqami bo'yicha profil (Oyniylarni bo'yicha)
    wk = g.groupby(g["week_start"].dt.isocalendar().week.astype(int))["gmv_uzs"].sum()
    print("WEEKLY GMV PROFILE (top 10):", {int(k): float(v) for k, v in wk.sort_values(ascending=False).head(10).items()})

    # kampaniya uplift'i: kampaniya oldingi vs keyingi hafta GMV
    marketing = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/data/raw/marketing_calendar.csv.gz", low_memory=False)
    uplift = {}
    for _, camp in marketing.iterrows():
        pre = g[(g["l1_id"] == camp["l1_id"]) & (g["week_start"] < camp["start_date"])]["gmv_uzs"].sum() if camp["l1_id"] is not None else g[(g["week_start"] < camp["start_date"])]["gmv_uzs"].sum()
        post = g[(g["l1_id"] == camp["l1_id"]) & (g["week_start"] > camp["end_date"])]["gmv_uzs"].sum() if camp["l1_id"] is not None else g[(g["week_start"] > camp["end_date"])]["gmv_uzs"].sum()
        uplift[int(camp["campaign_id"])] = {"name": camp["campaign_name"], "l1_id": camp["l1_id"], "start": str(camp["start_date"]), "end": str(camp["end_date"]), "discount": float(camp["discount_depth"]), "pre_gmv": float(pre), "post_gmv": float(post), "uplift_pct": float((post - pre) / pre * 100) if pre else None}
    with open(OUT, "w") as fh:
        json.dump({"total_gmv": total_gmv, "total_orders": total_orders, "yearly_gmv": {str(k): float(v) for k, v in yearly.items()}, "category_share": {str(k): float(v) for k, v in share.items()}, "weekly_profile": {str(k): float(v) for k, v in wk.items()}, "campaigns": uplift}, fh, indent=2)
    print("SAVED", OUT)


if __name__ == "__main__":
    main()
