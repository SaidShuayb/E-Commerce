"""Yaxshilangan ML submit: GMV + orders uchun alohib LightGBM modellar."""

import json
import sys

import numpy as np
import pandas as pd
import lightgbm as lgb

sys.path.insert(0, "/Users/hp/Desktop/T2-gmv-forecast")
from src.train import fit_lightgbm
from src.evaluate import write_run_journal
from src.db import get_engine
from sqlalchemy import text

RUN_MODEL = "lgbm_v3"
TRAIN_CUT = "2026-07-13"
TEST_START = "2026-07-20"
TEST_END = "2026-09-13"


def build_features(frame: pd.DataFrame, marketing: pd.DataFrame) -> pd.DataFrame:
    f = frame.copy()
    f = f.sort_values(["l1_id", "week_start"])
    for lag, col in [(1, "gmv_uzs"), (4, "gmv_uzs"), (8, "gmv_uzs"), (13, "gmv_uzs"), (1, "orders_cnt"), (4, "orders_cnt"), (8, "orders_cnt"), (13, "orders_cnt")]:
        f[f"lag_{lag}_{col}"] = f.groupby("l1_id")[col].shift(lag)
    f["trend_slope"] = f.groupby("l1_id")["gmv_uzs"].transform(lambda s: s.rolling(4, min_periods=2).apply(lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) >= 2 else 0.0, raw=False))
    f["month"] = f["week_start"].dt.month
    f["is_black_friday"] = (f["week_start"].dt.month == 11) & (f["week_start"].dt.day == 10)
    m = f.merge(marketing, on="l1_id", how="left")
    m["campaign_discount"] = m["discount_depth"].fillna(0.0)
    m["campaign_flag"] = (m["week_start"] >= m["start_date"]) & (m["week_start"] <= m["end_date"])
    return m


def main():
    f = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/reports/eda_weekly_gmv.csv", low_memory=False)
    f["week_start"] = pd.to_datetime(f["week_start"])
    marketing = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/data/raw/marketing_calendar.csv.gz", low_memory=False)
    feats = build_features(f, marketing)
    tr = feats[feats["week_start"] < pd.Timestamp(TRAIN_CUT)]
    feature_cols = [c for c in feats.columns if c not in ["week_start", "l1_id", "gmv_uzs", "orders_cnt", "l1_name", "launch_date", "campaign_id", "campaign_name", "start_date", "end_date", "announced_at", "campaign_discount", "campaign_flag"]]
    te = feats[(feats["week_start"] >= pd.Timestamp(TEST_START)) & (feats["week_start"] <= pd.Timestamp(TEST_END))].copy()
    if len(te) == 0:
        rows = []
        for l1_id in sorted(tr["l1_id"].unique()):
            g = tr[tr["l1_id"] == l1_id].sort_values("week_start")
            last = g.iloc[-1]
            for week in pd.date_range(TEST_START, TEST_END, freq="7D"):
                r = {c: 0.0 for c in feature_cols}
                r.update({
                    f"lag_1_gmv_uzs": float(last["gmv_uzs"]), f"lag_4_gmv_uzs": float(last["gmv_uzs"]), f"lag_8_gmv_uzs": float(last["gmv_uzs"]), f"lag_13_gmv_uzs": float(last["gmv_uzs"]),
                    f"lag_1_orders_cnt": float(last["orders_cnt"]), f"lag_4_orders_cnt": float(last["orders_cnt"]), f"lag_8_orders_cnt": float(last["orders_cnt"]), f"lag_13_orders_cnt": float(last["orders_cnt"]),
                    "trend_slope": float(last.get("trend_slope") or 0.0), "month": int(week.month), "is_black_friday": 0, "campaign_discount": 0.0, "campaign_flag": 0,
                })
                rows.append({"week_start": week, "l1_id": int(l1_id), **r})
        te = pd.DataFrame(rows)

    feature_cols = [c for c in feats.columns if c not in ["week_start", "l1_id", "gmv_uzs", "orders_cnt", "l1_name", "launch_date", "campaign_id", "campaign_name", "start_date", "end_date", "announced_at", "campaign_discount", "campaign_flag"]]
    gmv_model = fit_lightgbm(tr[feature_cols].to_numpy(float), np.log1p(tr["gmv_uzs"].to_numpy(float)))
    ord_model = fit_lightgbm(tr[feature_cols].to_numpy(float), tr["orders_cnt"].to_numpy(float))
    log_pred = gmv_model.predict(te[feature_cols].to_numpy(float))
    pred_gmv = np.expm1(log_pred)
    pred_ord = ord_model.predict(te[feature_cols].to_numpy(float))
    te["gmv_pred"] = pred_gmv
    te["orders_pred"] = pred_ord

    engine = get_engine()
    with engine.begin() as conn:
        res = conn.execute(
            text("INSERT INTO ml.model_runs (student_name, model_name, model_version, params, git_commit, round_id, created_at, db_user) VALUES ('team_g8', :model, :version, :params, :commit, 2, now(), 't2_student') RETURNING run_id"),
            {"model": RUN_MODEL, "version": "v1", "params": json.dumps({"features": feature_cols, "train_cutoff": TRAIN_CUT}), "commit": "64b917eb"},
        )
        run_id = str(res.scalar_one())
        for r in te.itertuples():
            conn.execute(
                text("INSERT INTO ml.category_week_forecast (run_id, l1_id, week_start, gmv_pred, orders_pred) VALUES (:run_id, :l1_id, :week_start, :gmv_pred, :orders_pred)"),
                {"run_id": run_id, "l1_id": int(r.l1_id), "week_start": r.week_start, "gmv_pred": float(r.gmv_pred), "orders_pred": float(r.orders_pred)},
            )
    print("ML RUN:", run_id, "N_PREDS:", len(te))

    with engine.begin() as conn:
        cur = conn.execute(text("SELECT eval.score_run(:rid)"), {"rid": run_id})
        rows = cur.fetchall()
        for r in rows:
            print("SCORE:", r)
    journal = write_run_journal(
        run_id=run_id,
        model=RUN_MODEL,
        fold_scores=[{"fold_id": 2, "train_cutoff": TRAIN_CUT, "test_start": TEST_START, "test_end": TEST_END, "score": None}],
        score_run_result={"run_id": run_id, "round_id": 2, "score": None, "status": None},
    )
    print("JOURNAL:", journal)


if __name__ == "__main__":
    main()
