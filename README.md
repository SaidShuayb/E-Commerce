# T2 GMV Forecast (team_g8)

Haftalik GMV va buyurtmalar sonini L1 kategoriya bo'yicha prognoz qilish loyihasi.

## Tez start

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env  # PGHOST/PGPORT/PGDATABASE/PGUSER/PGPASSWORD to'ldiring
```

## Asosiy buyruqlar

```powershell
# Ma'lumot eksport (DB kerak)
python export_data.py

# Audit / EDA / Backtest
python scripts/run_audits.py
python scripts/eda.py
python scripts/eda_full.py
python scripts/backtest.py

# Final submit (joriy roundga yozadi va eval.score_run chaqiradi)
python scripts/final_submit.py

# 11.11 va budget stsenariylari
python scripts/scenario_11_11.py

# Testlar
python -m pytest tests -q
```

## Artefaktlar

- `reports/REPORT.md` — yakuniy hisobot.
- `reports/runs/*.json` — run jurnallari (38,39,40,41,42,44).
- `reports/final_forecasts.json` — 2026-09-28..2026-11-22 final prognoz.
- `reports/scenarios_11_11.json` — 11.11 va budget ±20% stsenariylari.
- `reports/backtest_results.json` — 2 fold backtest.
- `reports/audit/*.json` — audit natijalari.
- `notebooks/final_model_test.ipynb` — test notebook.

## Muhim eslatmalar

- `.env` dagi parolni gitga qo'shmang.
- `eval.score_run` kvotasi: kuniga 10 ta/student.
- Final model: LightGBM, GMV `log1p`, orders alohida model, lag 1/4/8/13 + trend + month + black friday + discount_depth.
- Joriy eng yaxshi score: **0.224784** (run 44, below_pass; baseline 0.179018).
