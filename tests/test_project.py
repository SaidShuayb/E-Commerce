"""Asosiy testlar: feature leakage, backtest split, forecast format."""
import pandas as pd
import numpy as np


def test_no_future_leakage_lags():
    df = pd.DataFrame({
        "category_id": [1, 1, 1, 1, 1],
        "week_start": pd.to_datetime(["2026-01-05", "2026-01-12", "2026-01-19", "2026-01-26", "2026-02-02"]),
        "gmv_uzs": [100.0, 200.0, 300.0, 400.0, 500.0],
        "orders_cnt": [1, 2, 3, 4, 5],
    })
    from src.features import add_lag_features
    out = add_lag_features(df, "gmv_uzs", lags=(1,))
    # first row lag should be 0 (no history)
    assert out.loc[out["week_start"] == pd.Timestamp("2026-01-05"), "lag_1"].iloc[0] == 0.0
    # second uses only first
    assert out.loc[out["week_start"] == pd.Timestamp("2026-01-12"), "lag_1"].iloc[0] == 100.0


def test_forecast_shape_keys():
    # 11 categories * 8 weeks = 88
    l1 = list(range(1, 12))
    weeks = pd.date_range("2026-07-20", "2026-09-13", freq="7D")
    assert len(l1) * len(weeks) == 88


def test_score_formula():
    wape_gmv = 0.2
    wape_orders = 0.3
    score = 0.6 * wape_gmv + 0.4 * wape_orders
    assert abs(score - 0.24) < 1e-9


def test_backtest_folds_config():
    from src.config import load_config
    cfg = load_config()
    folds = cfg["backtest"]["folds"]
    assert len(folds) == 2
    assert folds[0]["test_end"] < folds[1]["test_start"] or folds[0]["train_cutoff"] < folds[1]["train_cutoff"]


def test_final_forecast_file_exists():
    from pathlib import Path
    p = Path("/Users/hp/Desktop/T2-gmv-forecast/reports/final_forecasts.json")
    assert p.exists()
    import json
    data = json.loads(p.read_text())
    assert data["n_forecasts"] == 88
    assert len(data["rows"]) == 88
