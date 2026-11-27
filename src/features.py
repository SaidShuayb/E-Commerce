"""Feature engineering for T2 weekly GMV forecasts.

Muhim tomonli xavf himoyasi:
- Har bir feature faqat prognoz nuqtasiga (shu kunni qo'shgan holda) ma'lum bo'lgan
  ma'lumotdan hisoblanadi. Lag / trend featurelar prognoz nuqtasidan OLDINGI haftalarni
  ishlatadi.
- Test davrida haqiqiy marketing sarfi va trafik ishlatilmaydi; faqat raw.marketing_plan_weekly
  rejalashtirilgan byudjet ma'lumotlari ishlatiladi.
- Tasodifiy (random) split bo'lmagan, faqat vaqt bo'yicha validatsiya qilinadi.
"""

from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd

DEFAULT_LAGS = (1, 4, 8, 13)
DEFAULT_TREND_WINDOW = 4

# Bayramlar / kalendar belgileri (oy, kuni -> hafta raqami yoki bayroncha)
HOLIDAYS: Dict[int, Dict[int, str]] = {
    11: {11: "11_11_mega_sale"},
}


def add_lag_features(frame: pd.DataFrame, value_col: str, lags=DEFAULT_LAGS) -> pd.DataFrame:
    f = frame.sort_values(["category_id", "week_start"]).copy()
    for lag in lags:
        rows = []
        for _, g in f.groupby("category_id", sort=False):
            v = g[value_col].to_numpy(dtype=float)
            n = len(v)
            group_rows = []
            for i in range(n):
                hist = v[max(0, i - lag): i]
                group_rows.append(float(np.mean(hist)) if hist.size else 0.0)
            rows.append(group_rows)
        f[f"lag_{lag}"] = [x for group in rows for x in group]
    return f


def add_trend_features(frame: pd.DataFrame, value_col: str, window: int = DEFAULT_TREND_WINDOW) -> pd.DataFrame:
    f = frame.sort_values(["category_id", "week_start"]).copy()
    slopes = []
    for _, g in f.groupby("category_id", sort=False):
        v = g[value_col].to_numpy(dtype=float)
        n = len(v)
        group_slopes = []
        for i in range(n):
            hist = v[max(0, i - window): i]
            if len(hist) >= 2:
                x = np.arange(len(hist), dtype=float)
                group_slopes.append(float(np.polyfit(x, hist, 1)[0]))
            else:
                group_slopes.append(0.0)
        slopes.append(group_slopes)
    f["trend_slope"] = [x for group in slopes for x in group]
    return f


def add_calendar_features(frame: pd.DataFrame) -> pd.DataFrame:
    f = frame.copy()
    ws = pd.to_datetime(f["week_start"])
    f["week_start"] = ws
    f["iso_week"] = ws.dt.isocalendar().week.astype(int)
    f["month"] = ws.dt.month.astype(int)
    f["day_of_week"] = ws.dt.dayofweek.astype(int)
    f["is_black_friday"] = (ws.dt.month == 11) & (ws.dt.day == 27)  # 11.11 haftasi
    f["is_mustaqillik_kuni"] = False  # placeholder, filled from config/kalender
    return f


def add_campaign_features(
    frame: pd.DataFrame,
    campaign_frame: Optional[pd.DataFrame],
    category_id_col: str = "category_id",
) -> pd.DataFrame:
    f = frame.copy()
    if campaign_frame is None or len(campaign_frame) == 0:
        f["campaign_avg_discount"] = 0.0
        f["campaign_post_drop"] = False
        return f
    m = f.merge(campaign_frame, on=["week_start", category_id_col], how="left")
    m["campaign_avg_discount"] = m["campaign_avg_discount"].fillna(0.0)
    m["campaign_post_drop"] = m["campaign_post_drop"].fillna(False).astype(bool)
    return m


def add_marketing_features(frame: pd.DataFrame, marketing_frame: Optional[pd.DataFrame]) -> pd.DataFrame:
    f = frame.copy()
    if marketing_frame is None or len(marketing_frame) == 0:
        f["planned_spend_week"] = 0.0
        return f
    m = f.merge(marketing_frame, on=["week_start"], how="left")
    m["planned_spend_week"] = m["planned_spend_week"].fillna(0.0)
    return m


def compute_features(
    frame: pd.DataFrame,
    campaign_frame: Optional[pd.DataFrame] = None,
    marketing_frame: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    f = frame.copy()
    f = add_lag_features(f, "gmv_uzs")
    f = add_trend_features(f, "gmv_uzs")
    f = add_calendar_features(f)
    f = add_campaign_features(f, campaign_frame)
    f = add_marketing_features(f, marketing_frame)
    return f.reset_index(drop=True)
