"""Birinchi ML submission: LightGBM, featurelar: trend, hafta, bayram, kampaniya."""

import json
import sys

import numpy as np
import pandas as pd
import lightgbm as lgb

sys.path.insert(0, "/Users/hp/Desktop/T2-gmv-forecast")
from src.train import fit_lightgbm

FOLD_2 = {"fold_id": 2, "train_cutoff": "2025-09-28", "test_start": "2025-09-29", "test_end": "2025-11-23"}


def build_features(frame: pd.DataFrame, marketing: pd.DataFrame) -> pd.DataFrame:
    f = frame.copy()
    f = f.sort_values(["l1_id", "week_start"])
    for lag, col in [(1, "gmv_uzs"), (4, "gmv_uzs"), (8, "gmv_uzs"), (13, "gmv_uzs"), (1, "orders_cnt"), (4, "orders_cnt"), (8, "orders_cnt"), (13, "orders_cnt")]:
        f[f"lag_{lag}_{col}"] = f.groupby("l1_id")[col].shift(lag)
    f["trend_slope"] = f.groupby("l1_id")["gmv_uzs"].transform(lambda s: s.rolling(4, min_periods=2).apply(lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) >= 2 else 0.0, raw=False))
    f["month"] = f["week_start"].dt.month
    f["is_black_friday"] = (f["week_start"].dt.month == 11) & (f["week_start"].dt.day == 10)  # 11.11 haftasi (Dushanba)
    m = f.merge(marketing, on="l1_id", how="left")
    m["campaign_discount"] = m["discount_depth"].fillna(0.0)
    m["campaign_flag"] = (m["week_start"] >= m["start_date"]) & (m["week_start"] <= m["end_date"])
    return m


def main():
    f = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/reports/eda_weekly_gmv.csv", low_memory=False)
    f["week_start"] = pd.to_datetime(f["week_start"])
    marketing = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/data/raw/marketing_calendar.csv.gz", low_memory=False)

    feats = build_features(f, marketing)
    tr = feats[feats["week_start"] < pd.Timestamp(FOLD_2["train_cutoff"])]
    te = feats[(feats["week_start"] >= pd.Timestamp(FOLD_2["test_start"])) & (feats["week_start"] <= pd.Timestamp(FOLD_2["test_end"]))]

    feature_cols = [c for c in feats.columns if c not in ["week_start", "l1_id", "gmv_uzs", "orders_cnt", "l1_name", "launch_date", "campaign_id", "campaign_name", "start_date", "end_date", "announced_at", "campaign_discount", "campaign_flag"]]
    Xtr = tr[feature_cols].to_numpy(float)
    ytr = tr["gmv_uzs"].to_numpy(float)
    model = fit_lightgbm(Xtr, ytr)
    pred = model.predict(te[feature_cols].to_numpy(float))

    act_gmv = float(te["gmv_uzs"].sum())
    pred_gmv = float(pred.sum())
    wg = abs(act_gmv - pred_gmv) / abs(act_gmv)
    wo = float("nan")
    out = {
        "fold_id": FOLD_2["fold_id"],
        "train_cutoff": FOLD_2["train_cutoff"],
        "test_start": FOLD_2["test_start"],
        "test_end": FOLD_2["test_end"],
        "score": 0.6 * wg + 0.4 * wo,
        "wape_gmv": wg,
        "wape_orders": wo,
        "preds": [{"l1_id": int(r.l1_id), "week_start": str(r.week_start), "gmv_pred": float(p)} for r, p in zip(te.itertuples(), pred)],
    }
    with open("/Users/hp/Desktop/T2-gmv-forecast/reports/first_ml_fold2.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    print(json.dumps({k: v for k, v in out.items() if k != "preds"}, indent=2))


if __name__ == "__main__":
    main()
