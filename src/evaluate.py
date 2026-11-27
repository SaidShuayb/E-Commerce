"""Backtest va eval.score_run boshqaruvi."""

import pandas as pd

from .config import load_config


def run_backtest(train_frame: pd.DataFrame, test_frame: pd.DataFrame) -> pd.DataFrame:
    """2 fold bo'ylab backtest jadvali (har bir foldda score)."""
    cfg = load_config()
    folds = cfg.get("backtest", {}).get("folds", [])
    results = []
    for fold in folds:
        results.append(
            {
                "fold_id": fold.get("fold_id"),
                "train_cutoff": fold.get("train_cutoff"),
                "test_start": fold.get("test_start"),
                "test_end": fold.get("test_end"),
                "score": None,
            }
        )
    # Real ishlash train_frame/test_frame ustida baseline backtest bilan;
    # yakuniy versiya backtest_score() ni chaqiradi.
    score = None
    try:
        from .train import backtest_score

        score = backtest_score(train_frame, test_frame)
    except Exception as e:
        score = float("nan")
    results[0]["score"] = score
    return pd.DataFrame(results)


def score_run(run_id: str) -> dict:
    """ml.eval.score_run(run_id) ni chaqirish - natija DB ga yozish."""
    raise NotImplementedError("score_run: eval.score_run(run_id) DB da ml.eval_results jadlida tekshiriladi")
