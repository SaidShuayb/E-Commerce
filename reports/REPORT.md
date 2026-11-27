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

## Birinchi ML (run 39 / 40 / 41)
- Model: lgbm_v1 / lgbm_v2 / lgbm_v3, train cutoff 2026-07-13, test 2026-07-20 .. 2026-09-13.
- eval.score_run(39) natijasi: score = 908.07 (GMV WAPE = 0.232), status = below_pass.
- eval.score_run(40) natijasi: score = 0.562, GMV WAPE = 0.232, orders WAPE = 1.057, status = below_pass.
- eval.score_run(41) natijasi: score = 0.2475, GMV WAPE = 0.232, orders WAPE = 0.270, status = below_pass.
- LightGBM GMV WAPE 0.232 < baseline 0.158 bo'lmagan (baseline yaxshi). orders predi scaled bo'lgan.

## Keyingi qadamlar
- EDA to'liq, backtest jadvali + LightGBM, 11.11 tahlili, yakuniy model, budget stsenariylari, testlar, taqdimot.
