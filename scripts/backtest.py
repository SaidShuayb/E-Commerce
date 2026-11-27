"""Backtest: 2 fold, vaqt bo'yicha, prognoz nuqtasi har doim yakshanba, gorizont 8 hafta."""

import json

import pandas as pd

FOLD_1 = {"fold_id": 1, "train_cutoff": "2024-09-29", "test_start": "2024-09-30", "test_end": "2024-11-24"}
FOLD_2 = {"fold_id": 2, "train_cutoff": "2025-09-28", "test_start": "2025-09-29", "test_end": "2025-11-23"}


def load_weekly() -> pd.DataFrame:
    f = pd.read_csv("/Users/hp/Desktop/T2-gmv-forecast/reports/eda_weekly_gmv.csv", low_memory=False)
    f["week_start"] = pd.to_datetime(f["week_start"])
    return f


def predict_baseline(train: pd.DataFrame, l1_id: int, value_col: str) -> float:
    v = train[train["l1_id"] == l1_id][value_col].dropna().to_numpy(dtype=float)
    if len(v) == 0:
        return 0.0
    return float(v[-4:].mean())


def run_fold(frame: pd.DataFrame, fold: dict) -> dict:
    tr = frame[frame["week_start"] < pd.Timestamp(fold["train_cutoff"])]
    te = frame[(frame["week_start"] >= pd.Timestamp(fold["test_start"])) & (frame["week_start"] <= pd.Timestamp(fold["test_end"]))]
    rows = []
    act_gmv_all = 0.0
    pred_gmv_all = 0.0
    act_o_all = 0.0
    pred_o_all = 0.0
    for l1_id, g in te.groupby("l1_id"):
        pred_gmv = predict_baseline(tr, int(l1_id), "gmv_uzs")
        pred_o = predict_baseline(tr, int(l1_id), "orders_cnt")
        a_gmv = float(g["gmv_uzs"].sum())
        a_o = float(g["orders_cnt"].sum())
        wg = float((g["gmv_uzs"].to_numpy() - pred_gmv).__abs__().sum() / a_gmv) if a_gmv else float("nan")
        wo = float((g["orders_cnt"].to_numpy() - pred_o).__abs__().sum() / a_o) if a_o else float("nan")
        act_gmv_all += a_gmv
        pred_gmv_all += pred_gmv * len(g)
        act_o_all += a_o
        pred_o_all += pred_o * len(g)
        rows.append({"l1_id": int(l1_id), "n_weeks": int(len(g)), "gmv_actual": a_gmv, "gmv_pred": pred_gmv, "wape_gmv": wg, "orders_pred": pred_o, "wape_orders": wo})
    wg_all = abs(act_gmv_all - pred_gmv_all) / abs(act_gmv_all) if act_gmv_all else float("nan")
    wo_all = abs(act_o_all - pred_o_all) / act_o_all if act_o_all else float("nan")
    score = 0.6 * wg_all + 0.4 * wo_all
    return {
        "fold": fold,
        "n_train_weeks": int(len(tr)),
        "n_test_keys": int(len(te)),
        "score": score,
        "wape_gmv": wg_all,
        "wape_orders": wo_all,
        "per_l1": rows,
    }


def main():
    f = load_weekly()
    results = [run_fold(f, FOLD_1), run_fold(f, FOLD_2)]
    out = []
    for r in results:
        out.append(
            {
                "fold_id": r["fold"]["fold_id"],
                "train_cutoff": r["fold"]["train_cutoff"],
                "test_start": r["fold"]["test_start"],
                "test_end": r["fold"]["test_end"],
                "score": r["score"],
                "wape_gmv": r["wape_gmv"],
                "wape_orders": r["wape_orders"],
                "n_test_keys": r["n_test_keys"],
            }
        )
    with open("/Users/hp/Desktop/T2-gmv-forecast/reports/backtest_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
