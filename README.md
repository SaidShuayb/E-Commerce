# T2 — E-commerce haftalik GMV prognozi (team_g8)

12 ta L1 kategoriya uchun 2026-09-28 .. 2026-11-22 (8 hafta) GMV va buyurtmalar sonini bashorat qilish.

- Maqsad: `score = 0.6·WAPE(GMV) + 0.4·WAPE(buyurtma) ≤ 0.155` (a'lo ≤ 0.135)
- Baseline (oxirgi 4 hafta o'rtachasi): taxminan `0.17`
- Test davri: 2026-09-28 .. 2026-11-22, prognoz nuqtasi: 2026-09-27 (hafta bo'sishi)
- 96 ta prognoz: 12 kategoriya × 8 hafta (`raw.forecast_targets`)

## Ishga tushirish

```bash
pip install -r requirements.txt
cp .env.example .env   # mentor tomonidan berilgan parolni kiritish
python -m src.predict --run-name <run_name>
```

## Loyihaviy ish tartibi

1. Universitetda: ulanish, baseline run, kerakli jadvallarni CSV/parquet ga chiqarish
2. Audit va vitrina (kunlik, haftalik, sandbox.g8_*)
3. Backtest (2 fold) va oddiy modellar: mavsumiy naive + o'sish, LightGBM
4. Kampaniya va reja byudjeti featurelari, 11.11 haftasi
5. Yakuniy run, eval.score_run, 96 qator
6. Repo, python -m src.predict, 3–4 ta test
7. REPORT.md va 10 daqiqalik taqdimot

## Muhim manolar

- DB: `10.20.9.24:5434`, bazaml: `ml_t2_sales_ecom`, login: `t2_student`
- Jamoa: `team_g8` (`ml.model_runs.student_name`)
- Sandbox jadvallar: `sandbox.g8_*` (faqat `g8_` prefikslari)
- Kuniga `eval.score_run()` limiti: 10 marta

## Hisobot

`reports/REPORT.md`
