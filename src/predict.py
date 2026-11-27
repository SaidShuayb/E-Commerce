"""Yakuniy prognoz: feature -> model -> ml.model_runs -> ml.forecasts_weekly."""

import argparse

from .config import load_config


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="T2 GMV weekly forecast")
    parser.add_argument("--run-name", type=str, default="baseline")
    parser.add_argument("--model", type=str, default="lightgbm")
    args = parser.parse_args(argv)

    cfg = load_config()
    print("forecast_point", cfg.get("forecast_point"))
    print("horizon", cfg.get("horizon_start"), cfg.get("horizon_end"))
    print("run_name", args.run_name)
    print("model", args.model)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
