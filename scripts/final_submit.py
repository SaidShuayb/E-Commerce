"""FINAL RUN: yakuniy LightGBM modeli (GMV log1p + orders) bilan final submit.

- ml.model_runs ga run yaratiladi (round avtomatik joriy bo'ladi).
- ml.category_week_forecast ga joriy round test key'lari uchun prediyksi yoziladi.
- eval.score_run(run_id) bilan final score olinadi va eval.results ga yoziladi.
- reports/runs/<run_id>.json ga journal yoziladi.
- reports/final_forecasts.json ga final muddat (2026-09-28..2026-11-22) prediyksi.
"""

import json
import subprocess
import sys
from datetime import date

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/hp/Desktop/T2-gmv-forecast")
from src.train import fit_lightgbm
from src.evaluate import write_run_journal
from src.db import get_engine
from sqlalchemy import text

MODEL = "lgbm_final"
VERSION = "v1"
TRAIN_CUT = "2026-07-13"
TEST_START = "2026-07-20"
TEST_END = "2026-09-13"
FINAL_START = date(2026, 9, 28)
FINAL_END = date(2026, 11, 22)
STUDENT = "team_g8"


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


FEATURE_EXCLUDE = ["week_start", "l1_id", "gmv_uzs", "orders_cnt", "l1_name", "launch_date", "campaign_id", "campaign_name", "start_date", "end_date", "announced_at", "campaign_discount", "campaign_flag"]


def final_feature_cols(feats: pd.DataFrame) -> list:
    return [c for c in feats.columns if c not in FEATURE_EXCLUDE]


def predict_window(tr: pd.DataFrame, te: pd.DataFrame):
    feature_cols = final_feature_cols(tr)
    gmv_model = fit_lightgbm(tr[feature_cols].to_numpy(float), np.log1p(tr["gmv_uzs"].to_numpy(float)))
    ord_model = fit_lightgbm(tr[feature_cols].to_numpy(float), tr["orders_cnt"].to_numpy(float))
    log_pred = gmv_model.predict(te[feature_cols].to_numpy(float))
    pred_gmv = np.expm1(log_pred)
    pred_ord = ord_model.predict(te[feature_cols].to_numpy(float))
    out = te.copy()
    out["gmv_pred"] = pred_gmv
    out["orders_pred"] = pred_ord
    return out, feature_cols, {"gmv_model": gmv_model, "ord_model": ord_model, "feature_cols": feature_cols}


def synth_final_rows(tr: pd.DataFrame, l1_ids: list, weeks: list) -> pd.DataFrame:
    rows = []
    feature_cols = final_feature_cols(tr)
    for l1_id in l1_ids:
        g = tr[tr["l1_id"] == l1_id].sort_values("week_start")
        last = g.iloc[-1]
        for week in weeks:
            r = {c: 0.0 for c in feature_cols}
            r.update({
                "lag_1_gmv_uzs": float(last["gmv_uzs"]), "lag_4_gmv_uzs": float(last["gmv_uzs"]), "lag_8_gmv_uzs": float(last["gmv_uzs"]), "lag_13_gmv_uzs": float(last["gmv_uzs"]),
                "lag_1_orders_cnt": float(last["orders_cnt"]), "lag_4_orders_cnt": float(last["orders_cnt"]), "lag_8_orders_cnt": float(last["orders_cnt"]), "lag_13_orders_cnt": float(last["orders_cnt"]),
                "trend_slope": float(last.get("trend_slope") or 0.0), "month": int(week.month), "is_black_friday": 0, "campaign_discount": 0.0, "campaign_flag": 0,
            })
            rows.append({"week_start": week, "l1_id": int(l1_id), **r})
    return pd.DataFrame(rows)


def main():
    f = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/reports/eda_weekly_gmv.csv", low_memory=False)
    f["week_start"] = pd.to_datetime(f["week_start"])
    marketing = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/data/raw/marketing_calendar.csv.gz", low_memory=False)
    feats = build_features(f, marketing)
    tr = feats[feats["week_start"] < pd.Timestamp(TRAIN_CUT)].copy()
    te = feats[(feats["week_start"] >= pd.Timestamp(TEST_START)) & (feats["week_start"] <= pd.Timestamp(TEST_END))].copy()

    feature_cols = final_feature_cols(tr)
    if len(te) == 0:
        test_weeks = [pd.Timestamp(w) for w in pd.date_range(TEST_START, TEST_END, freq="7D")]
        te = synth_final_rows(tr, sorted(tr["l1_id"].unique()), test_weeks)
    res, feature_cols, models = predict_window(tr, te)

    final_weeks = [pd.Timestamp(w) for w in pd.date_range(FINAL_START, FINAL_END, freq="7D")]
    l1_ids = sorted(tr["l1_id"].unique())
    final_te = synth_final_rows(tr, l1_ids, final_weeks)
    final_pred = np.expm1(models["gmv_model"].predict(final_te[feature_cols].to_numpy(float)))
    final_te["gmv_pred"] = final_pred
    final_te["orders_pred"] = models["ord_model"].predict(final_te[feature_cols].to_numpy(float))
    final_out = final_te[["week_start", "l1_id", "gmv_pred", "orders_pred"]].copy()
    with open("/Users/hp/Desktop/T2-gmv-forecast/reports/final_forecasts.json", "w") as fh:
        json.dump(
            {
                "model": MODEL,
                "version": VERSION,
                "horizon_start": str(FINAL_START),
                "horizon_end": str(FINAL_END),
                "n_forecasts": int(len(final_out)),
                "rows": [
                    {"week_start": str(r["week_start"]), "l1_id": int(r["l1_id"]), "gmv_pred": float(r["gmv_pred"]), "orders_pred": float(r["orders_pred"])}
                    for r in final_out.to_dict(orient="records")
                ],
            },
            fh,
            indent=2,
            default=str,
        )
    print("FINAL FORECASTS SAVED:", len(final_out))

    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd="/Users/hp/Desktop/T2-gmv-forecast").decode().strip()
    engine = get_engine()
    with engine.begin() as conn:
        rid = int(conn.execute(text("INSERT INTO ml.model_runs (student_name, model_name, model_version, params, git_commit, round_id, created_at, db_user) VALUES ('team_g8', :model, :version, :params, :commit, 2, now(), 't2_student') RETURNING run_id"), {"model": MODEL, "version": VERSION, "params": json.dumps({"features": feature_cols, "train_cutoff": TRAIN_CUT}), "commit": commit}).scalar_one())
        for r in res.itertuples():
            conn.execute(
                text("INSERT INTO ml.category_week_forecast (run_id, l1_id, week_start, gmv_pred, orders_pred) VALUES (:run_id, :l1_id, :week_start, :gmv_pred, :orders_pred)"),
                {"run_id": rid, "l1_id": int(r.l1_id), "week_start": r.week_start, "gmv_pred": float(r.gmv_pred), "orders_pred": float(r.orders_pred)},
            )
    print("ML RUN:", rid, "N_PREDS:", len(te))

    with engine.begin() as conn:
        cur = conn.execute(text("SELECT * FROM eval.score_run(:rid)"), {"rid": rid})
        rows = cur.fetchall()
        for r in rows:
            print("SCORE:", tuple(r))

    with engine.begin() as conn:
        rs = conn.execute(text("SELECT * FROM eval.results WHERE run_id = :rid"), {"rid": rid}).mappings().first()
    score_run_result = dict(rs) if rs else {"run_id": rid, "round_id": 2, "status": "unknown"}
    journal = write_run_journal(
        run_id=str(rid),
        model=MODEL,
        fold_scores=[{"fold_id": 2, "train_cutoff": TRAIN_CUT, "test_start": TEST_START, "test_end": TEST_END, "score": None}],
        score_run_result=score_run_result,
    )
    print("JOURNAL:", journal)


if __name__ == "__main__":
    main()
