"""Yakuniy prognoz: feature -> model -> ml.model_runs -> ml.forecasts_weekly.

Buyruq: python -m src.predict --run-name <run_name>
"""

import argparse
import json
import subprocess
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from .config import BASE_DIR, load_config
from .db import get_engine

STUDENT_NAME = "team_g8"
G8_PREFIX = "g8_"


def git_commit() -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(BASE_DIR)).decode().strip()


def load_features() -> pd.DataFrame:
    """Local da saqlangan (data/) kunlik/haftalik jadvallardan featurelar."""
    from pathlib import Path as _P

    p = BASE_DIR / "data" / "weekly_cat.parquet"
    if not p.exists():
        raise FileNotFoundError(f"Ma'lumot topilmadi: {p}. Avval SQL da eksport qiling.")
    return pd.read_parquet(p)


def predict_forecasts(features: pd.DataFrame, model) -> pd.DataFrame:
    X = features.drop(columns=["week_start", "category_id", "gmv_uzs", "orders_cnt"], errors="ignore")
    preds = model.predict(X)
    out = features.copy()
    out["pred_gmv_uzs"] = preds
    out["pred_orders_cnt"] = (preds * float((features["orders_cnt"].mean() or 1))).round().astype(int)
    return out


def run_forecast(run_name: str, model_name: str = "lightgbm", features: pd.DataFrame = None) -> dict:
    cfg = load_config()
    engine = get_engine()
    commit = git_commit()
    params = {"model": model_name, "seed": (cfg.get("model") or {}).get("seed"), "forecast_point": cfg.get("forecast_point")}
    with engine.begin() as conn:
        res = conn.execute(
            text(
                "INSERT INTO ml.model_runs (student_name, model_name, params, git_commit, created_at) "
                "VALUES (:student, :model, :params, :commit, now()) RETURNING id"
            ),
            {"student": STUDENT_NAME, "model": model_name, "params": json.dumps(params), "commit": commit},
        )
        run_id = str(res.scalar_one())
        rows = []
        if features is not None and len(features) > 0:
            for _, r in features.iterrows():
                rows.append(
                    {
                        "run_id": run_id,
                        "week_start": r["week_start"],
                        "category_id": int(r["category_id"]),
                        "gmv_uzs": float(r.get("pred_gmv_uzs") or 0.0),
                        "orders_cnt": int(r.get("pred_orders_cnt") or 0),
                    }
                )
        for r in rows:
            conn.execute(
                text(
                    "INSERT INTO ml.forecasts_weekly (run_id, week_start, category_id, gmv_uzs, orders_cnt) "
                    "VALUES (:run_id, :week_start, :category_id, :gmv_uzs, :orders_cnt)"
                ),
                r,
            )
    expected = int((cfg.get("categories") or {}).get("l1_count") or 12) * int(cfg.get("horizon_weeks") or 8)
    return {"run_id": run_id, "rows_written": len(rows), "expected": expected, "git_commit": commit, "model": model_name}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="T2 GMV weekly forecast")
    parser.add_argument("--run-name", type=str, default="baseline")
    parser.add_argument("--model", type=str, default="lightgbm")
    args = parser.parse_args(argv)

    cfg = load_config()
    features = load_features()
    model = None
    if args.model == "lightgbm":
        from .train import fit_lightgbm

        model = fit_lightgbm(features.drop(columns=["week_start", "category_id", "gmv_uzs", "orders_cnt", "pred_gmv_uzs", "pred_orders_cnt"], errors="ignore").to_numpy(float), features["gmv_uzs"].to_numpy(float))
        features = predict_forecasts(features, model)

    result = run_forecast(args.run_name, args.model, features=features)
    print(json.dumps(result, default=str, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
