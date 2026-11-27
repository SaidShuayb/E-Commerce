"""Yakuniy prognoz: feature -> model -> local forecast (+ optional DB submit).

Buyruq:
  python -m src.predict --run-name final
  python -m src.predict --run-name final --submit  # DBga yozadi va eval.score_run chaqiradi
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BASE_DIR, load_config
from .db import get_engine
from .train import fit_lightgbm
from sqlalchemy import text

STUDENT_NAME = "team_g8"
EDA_CSV = BASE_DIR / "reports" / "eda_weekly_gmv.csv"
MARKETING = BASE_DIR / "data" / "raw" / "marketing_calendar.csv.gz"


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(BASE_DIR)).decode().strip()
    except Exception:
        return "unknown"


def build_features(frame: pd.DataFrame, marketing: pd.DataFrame) -> pd.DataFrame:
    f = frame.copy()
    f = f.sort_values(["l1_id", "week_start"])
    for lag, col in [(1, "gmv_uzs"), (4, "gmv_uzs"), (8, "gmv_uzs"), (13, "gmv_uzs"), (1, "orders_cnt"), (4, "orders_cnt"), (8, "orders_cnt"), (13, "orders_cnt")]:
        f[f"lag_{lag}_{col}"] = f.groupby("l1_id")[col].shift(lag)
    f["trend_slope"] = f.groupby("l1_id")["gmv_uzs"].transform(
        lambda s: s.rolling(4, min_periods=2).apply(lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) >= 2 else 0.0, raw=False)
    )
    f["month"] = f["week_start"].dt.month
    f["is_black_friday"] = (f["week_start"].dt.month == 11) & (f["week_start"].dt.day == 10)
    m = f.merge(marketing, on="l1_id", how="left")
    m["campaign_discount"] = m.get("discount_depth", 0.0)
    m["campaign_discount"] = m["campaign_discount"].fillna(0.0)
    m["campaign_flag"] = False
    if "start_date" in m.columns and "end_date" in m.columns:
        m["start_date"] = pd.to_datetime(m["start_date"], errors="coerce")
        m["end_date"] = pd.to_datetime(m["end_date"], errors="coerce")
        m["campaign_flag"] = (m["week_start"] >= m["start_date"]) & (m["week_start"] <= m["end_date"])
    return m


def feature_cols(feats: pd.DataFrame):
    exclude = {"week_start", "l1_id", "gmv_uzs", "orders_cnt", "l1_name", "launch_date", "campaign_id", "campaign_name", "start_date", "end_date", "announced_at", "campaign_discount", "campaign_flag"}
    return [c for c in feats.columns if c not in exclude]


def synth_rows(tr: pd.DataFrame, l1_ids, weeks, cols):
    rows = []
    for l1_id in l1_ids:
        g = tr[tr["l1_id"] == l1_id].sort_values("week_start")
        last = g.iloc[-1]
        for week in weeks:
            r = {c: 0.0 for c in cols}
            r.update({
                "lag_1_gmv_uzs": float(last["gmv_uzs"]), "lag_4_gmv_uzs": float(last["gmv_uzs"]), "lag_8_gmv_uzs": float(last["gmv_uzs"]), "lag_13_gmv_uzs": float(last["gmv_uzs"]),
                "lag_1_orders_cnt": float(last["orders_cnt"]), "lag_4_orders_cnt": float(last["orders_cnt"]), "lag_8_orders_cnt": float(last["orders_cnt"]), "lag_13_orders_cnt": float(last["orders_cnt"]),
                "trend_slope": float(last.get("trend_slope") or 0.0), "month": int(pd.Timestamp(week).month), "is_black_friday": 0, "campaign_discount": 0.0, "campaign_flag": 0,
            })
            rows.append({"week_start": pd.Timestamp(week), "l1_id": int(l1_id), **r})
    return pd.DataFrame(rows)


def train_and_predict(run_name: str):
    cfg = load_config()
    if not EDA_CSV.exists():
        raise FileNotFoundError(f"Ma'lumot topilmadi: {EDA_CSV}. Avval export/eda qiling.")
    f = pd.read_csv(EDA_CSV, low_memory=False)
    f["week_start"] = pd.to_datetime(f["week_start"])
    marketing = pd.read_csv(MARKETING, low_memory=False) if MARKETING.exists() else pd.DataFrame(columns=["l1_id"])
    feats = build_features(f, marketing)
    train_cut = "2026-07-13"
    tr = feats[feats["week_start"] < pd.Timestamp(train_cut)].copy()
    cols = feature_cols(tr)

    gmv_model = fit_lightgbm(tr[cols].to_numpy(float), np.log1p(tr["gmv_uzs"].to_numpy(float)))
    ord_model = fit_lightgbm(tr[cols].to_numpy(float), tr["orders_cnt"].to_numpy(float))

    horizon_start = pd.Timestamp(cfg.get("horizon_start", "2026-09-28"))
    horizon_end = pd.Timestamp(cfg.get("horizon_end", "2026-11-22"))
    weeks = pd.date_range(horizon_start, horizon_end, freq="7D")
    l1_ids = sorted(tr["l1_id"].unique())
    te = synth_rows(tr, l1_ids, weeks, cols)
    te["gmv_pred"] = np.expm1(gmv_model.predict(te[cols].to_numpy(float)))
    te["orders_pred"] = ord_model.predict(te[cols].to_numpy(float))

    out = {
        "model": "lgbm_final",
        "run_name": run_name,
        "horizon_start": str(horizon_start.date()),
        "horizon_end": str(horizon_end.date()),
        "n_forecasts": int(len(te)),
        "rows": [
            {"week_start": str(r.week_start.date()), "l1_id": int(r.l1_id), "gmv_pred": float(r.gmv_pred), "orders_pred": float(r.orders_pred)}
            for r in te.itertuples()
        ],
    }
    out_path = BASE_DIR / "reports" / "final_forecasts.json"
    out_path.write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
    return out


def submit_to_db(forecast: dict, run_name: str):
    commit = git_commit()
    engine = get_engine()
    rows = forecast["rows"]
    with engine.begin() as conn:
        rid = int(conn.execute(text(
            "INSERT INTO ml.model_runs (student_name, model_name, model_version, params, git_commit, round_id, created_at, db_user) "
            "VALUES (:student, :model, :version, :params, :commit, 2, now(), 't2_student') RETURNING run_id"
        ), {
            "student": STUDENT_NAME, "model": "lgbm_final", "version": run_name,
            "params": json.dumps({"source": "src.predict", "run_name": run_name}), "commit": commit,
        }).scalar_one())
        for r in rows:
            conn.execute(text(
                "INSERT INTO ml.category_week_forecast (run_id, l1_id, week_start, gmv_pred, orders_pred) "
                "VALUES (:run_id, :l1_id, :week_start, :gmv_pred, :orders_pred)"
            ), {"run_id": rid, "l1_id": int(r["l1_id"]), "week_start": r["week_start"], "gmv_pred": float(r["gmv_pred"]), "orders_pred": float(r["orders_pred"])})
    with engine.begin() as conn:
        score_rows = conn.execute(text("SELECT * FROM eval.score_run(:rid)"), {"rid": rid}).fetchall()
    return {"run_id": rid, "score": [tuple(r) for r in score_rows]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="T2 GMV weekly forecast")
    parser.add_argument("--run-name", type=str, default="final")
    parser.add_argument("--model", type=str, default="lightgbm")
    parser.add_argument("--submit", action="store_true", help="DBga yozib eval.score_run chaqiradi (kvota sarflaydi)")
    args = parser.parse_args(argv)

    forecast = train_and_predict(args.run_name)
    result = {"run_name": args.run_name, "model": args.model, "n_forecasts": forecast["n_forecasts"], "output": str(BASE_DIR / "reports/final_forecasts.json")}
    if args.submit:
        result["db"] = submit_to_db(forecast, args.run_name)
    print(json.dumps(result, default=str, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
