# T2 GMV prognozi - hisobot

## Maqsad
- 12 ta L1 kategoriya uchun 2026-09-28 .. 2026-11-22 (8 hafta) haftalik GMV va buyurtmalar sonini bashorat qilish.
- Asosiy metrika: score = 0.6·WAPE(GMV) + 0.4·WAPE(buyurtma) <= 0.155 (a'lo <= 0.135).
- Baseline (oxirgi 4 hafta o'rtachasi): ~0.17.

## Baseline (run 38)
- Model: baseline_sql (v1), run: ml.model_runs (student_name = team_g8).
- Round: 2 (as_of 2026-07-13, test 2026-07-20 .. 2026-09-13, n_keys = 88).
- eval.score_run(38) natijasi: score = 0.179018, wape_gmv = 0.158258, wape_orders = 0.210158, status = below_pass.
- O'tish chegarasi (relative, baseline*0.9): 0.1611. A'lo chegarasi (baseline*0.82): 0.1468.
- Coverage = 1.0 (88/88 valid, 0 extra, 0 invalid).

## Keyingi qadamlar
- EDA, backtest (2 fold), LightGBM, 11.11 tahlili, yakuniy model, stsenariylar, testlar, taqdimot.
