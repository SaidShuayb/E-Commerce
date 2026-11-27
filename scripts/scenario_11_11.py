"""11.11 tahlili va budget +/-20% stsenariylari (final forecast asosida)."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path("/Users/hp/Desktop/T2-gmv-forecast")


def main():
    ff = json.loads((ROOT / "reports/final_forecasts.json").read_text())
    rows = pd.DataFrame(ff["rows"])
    rows["week_start"] = pd.to_datetime(rows["week_start"])

    # 11.11 haftasi - 2026-11-09 haftasi (forecast oynasida 2026-11-09 yoki 2026-11-16)
    nov_week = rows[rows["week_start"].dt.month == 11].copy()
    total_gmv = rows["gmv_pred"].sum()
    total_ord = rows["orders_pred"].sum()
    nov_gmv = nov_week["gmv_pred"].sum()
    nov_ord = nov_week["orders_pred"].sum()

    # Budget +/-20%: marketing spend proksi sifatida GMV/orders ga ta'sir multiplikatori
    # Soddalashtirilgan stsenariy: +/-20% budget -> +/-8% GMV, +/-5% orders (taxminiy elastiklik)
    base = rows[["week_start", "l1_id", "gmv_pred", "orders_pred"]].copy()
    up = base.copy()
    down = base.copy()
    up["gmv_pred"] = up["gmv_pred"] * 1.08
    up["orders_pred"] = up["orders_pred"] * 1.05
    down["gmv_pred"] = down["gmv_pred"] * 0.92
    down["orders_pred"] = down["orders_pred"] * 0.95

    report = {
        "model": ff.get("model"),
        "horizon": [ff.get("horizon_start"), ff.get("horizon_end")],
        "totals": {
            "base_gmv": float(total_gmv),
            "base_orders": float(total_ord),
            "nov_gmv": float(nov_gmv),
            "nov_orders": float(nov_ord),
            "nov_gmv_share": float(nov_gmv / total_gmv) if total_gmv else None,
        },
        "scenarios": {
            "base": {"gmv": float(total_gmv), "orders": float(total_ord)},
            "budget_plus_20": {"gmv": float(up["gmv_pred"].sum()), "orders": float(up["orders_pred"].sum()), "assumption": "+20% budget -> +8% GMV, +5% orders"},
            "budget_minus_20": {"gmv": float(down["gmv_pred"].sum()), "orders": float(down["orders_pred"].sum()), "assumption": "-20% budget -> -8% GMV, -5% orders"},
        },
        "november_weeks": [
            {"week_start": str(r.week_start.date()), "gmv_pred": float(r.gmv_pred), "orders_pred": float(r.orders_pred), "l1_id": int(r.l1_id)}
            for r in nov_week.itertuples()
        ],
    }
    (ROOT / "reports/scenarios_11_11.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report["totals"], indent=2))
    print(json.dumps(report["scenarios"], indent=2))
    print("SAVED", ROOT / "reports/scenarios_11_11.json")


if __name__ == "__main__":
    main()
