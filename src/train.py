"""Train baselines va LightGBM model, backtest loyihasi."""

import numpy as np
import pandas as pd

from .features import DEFAULT_LAGS, DEFAULT_TREND_WINDOW


def fit_lightgbm(X: np.ndarray, y: np.ndarray, seed: int = 42):
    import lightgbm as lgb

    model = lgb.LGBMRegressor(
        objective="regression",
        metric="rmse",
        random_state=seed,
        n_estimators=400,
        learning_rate=0.05,
        num_leaves=31,
    )
    model.fit(X, y)
    return model


def baseline_forecast(frame: pd.DataFrame, category_id: int, value_col: str = "gmv_uzs") -> float:
    """Mavsumiy naive + o'sish: seasonal naive (oxirgi 4 hafta o'rtacha) + o'sish."""
    g = frame[frame["category_id"] == category_id].sort_values("week_start")
    v = g[value_col].to_numpy(dtype=float)
    if len(v) == 0:
        return 0.0
    last4 = v[-4:] if len(v) >= 4 else v
    anchor = float(np.mean(last4))
    # o'sishni oxirgi haftalik delta bo'yicha taxmin qilish
    if len(v) >= 2 and last4[-1] > 0:
        growth = (last4[-1] - last4[max(0, len(last4) - 2)]) / max(last4[max(0, len(last4) - 2)], 1e-9)
    else:
        growth = 0.0
    return max(anchor * (1.0 + growth), 1e-9)


def backtest_score(
    train_frame: pd.DataFrame,
    test_frame: pd.DataFrame,
    feature_frame: pd.DataFrame,
    value_col: str = "gmv_uzs",
    orders_col: str = "orders_cnt",
) -> float:
    """Vaqt bo'yicha backtest: train qismida feature/tuning, test davrida score."""
    if len(test_frame) == 0:
        return float("nan")
    preds = []
    for _, row in test_frame.iterrows():
        cat = row["category_id"]
        preds.append(baseline_forecast(train_frame, cat, value_col))
    pred = pd.DataFrame(
        {"category_id": test_frame["category_id"].to_numpy(), "gmv_uzs": preds}
    )
    merged = test_frame.merge(pred, on="category_id", how="left")
    denom = merged[value_col].abs().replace(0, np.nan).sum()
    if denom is None or np.isnan(denom) or denom == 0:
        return float("nan")
    wape_gmv = float((merged[value_col] - merged["gmv_uzs"]).abs().sum() / denom)
    orders_pred = test_frame.apply(lambda r: baseline_forecast(train_frame, r["category_id"], "orders_cnt"), axis=1)
    denom_o = test_frame["orders_cnt"].abs().replace(0, np.nan).sum()
    wape_orders = float((test_frame["orders_cnt"] - orders_pred).abs().sum() / denom_o) if denom_o else float("nan")
    return float(0.6 * wape_gmv + 0.4 * wape_orders)
