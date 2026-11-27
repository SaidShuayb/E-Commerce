import numpy as np
import pandas as pd
import pytest

from src.features import add_lag_features, add_trend_features, compute_features
from src.train import baseline_forecast


def _frame():
    return pd.DataFrame(
        {
            "week_start": pd.to_datetime(
                ["2026-01-05", "2026-01-12", "2026-01-19", "2026-01-26", "2026-02-02", "2026-02-09"]
            ),
            "category_id": [1] * 6,
            "gmv_uzs": [100.0, 110.0, 120.0, 130.0, 140.0, 150.0],
        }
    )


def test_lag_features_use_only_prior_weeks():
    f = add_lag_features(_frame(), "gmv_uzs", lags=(1, 4))
    last = f.iloc[-1]
    assert last["lag_1"] == pytest.approx(140.0)  # shu kunni qo'shgan holda emas
    assert last["lag_4"] == pytest.approx(125.0)  # oldingi 4 haftaning o'rtachasi (110,120,130,140)


def test_trend_features():
    f = add_trend_features(_frame(), "gmv_uzs", window=4)
    assert f.iloc[-1]["trend_slope"] == pytest.approx(10.0)


def test_compute_features_no_crash():
    f = compute_features(_frame())
    assert "lag_1" in f.columns
    assert "trend_slope" in f.columns


def test_baseline_forecast_uses_last_4w_mean():
    f = _frame()
    # mavsumiy naive + o'sish: last4 o'rtachasi 135, o'sish 7.14% -> 144.64
    assert baseline_forecast(f, 1) == pytest.approx(144.64, rel=1e-3)
