"""Backtest va eval.score_run boshqaruvi."""

import json
from pathlib import Path

import pandas as pd

from .config import BASE_DIR, load_config

RUNS_DIR = BASE_DIR / "reports" / "runs"


def write_run_journal(run_id: str, model: str, fold_scores: list, score_run_result: dict) -> Path:
    p = RUNS_DIR / f"{run_id}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "run_id": run_id,
        "model": model,
        "fold_scores": fold_scores,
        "score_run": score_run_result,
    }
    p.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")
    return p


def run_backtest(train_frame: pd.DataFrame, test_frame: pd.DataFrame) -> pd.DataFrame:
    """2 fold bo'ylab backtest jadvali (har bir foldda score)."""
    cfg = load_config()
    folds = cfg.get("backtest", {}).get("folds", [])
    from .train import backtest_score

    score = backtest_score(train_frame, test_frame)
    return pd.DataFrame(
        [
            {
                "fold_id": f.get("fold_id"),
                "train_cutoff": f.get("train_cutoff"),
                "test_start": f.get("test_start"),
                "test_end": f.get("test_end"),
                "score": score,
            }
            for f in folds
        ]
    )


def score_run(run_id: str) -> dict:
    """ml.eval.score_run(run_id) ni chaqirish - natija DB ga yozish."""
    from sqlalchemy import text

    from .db import get_engine

    engine = get_engine()
    with engine.begin() as conn:
        res = conn.execute(
            text("SELECT * FROM ml.eval_results WHERE run_id = :run_id"),
            {"run_id": run_id},
        )
        row = res.mappings().first()
    return dict(row) if row else {"run_id": run_id, "score": None}
