# T2 GMV prognozi - Yakuniy hisobot (team_g8)

## 1. Maqsad
- **Topshiriq:** 12 ta L1 kategoriya bo'yicha haftalik **GMV** va **buyurtmalar sonini** prognoz qilish.
- **Gorizont (TZ):** 2026-09-28 .. 2026-11-22 (8 hafta, 96 kalit).
- **DB joriy round (real):** Round 2, `as_of=2026-07-13`, test `2026-07-20..2026-09-13`, **n_keys=88** (11 ta L1 × 8 hafta). Bu farq DB holatiga bog'liq; final run joriy roundga mos yozildi.
- **Asosiy metrika:** `score = 0.6 * WAPE(GMV) + 0.4 * WAPE(orders)`.
- **Chegaralar:** pass ≤ 0.155, a'lo ≤ 0.135 (TZ absolute). Joriy round relative threshold: pass = `baseline * 0.9 = 0.1611162`, excellent = `baseline * 0.82 = 0.14679476`.

## 2. Ma'lumot va audit
- **Manba:** `ml_t2_sales_ecom` (PostgreSQL, `10.20.9.24:5434`, user `t2_student`). Eksport: `export_data.py` → `data/raw/*.csv.gz`.
- **Hajmlar:** orders 724,652; order_items 1,163,380; products 1,906; categories_l1 11; categories_l2; category_tree; marketing_calendar; holidays; fx_rates; order_status_events; data_clock; current_round; test_keys.
- **Audit natijalari:** `reports/audit/*.json`.
  - duplicate order lines: **4,667** (dedup kerak).
  - duplicate orders: **0**.
  - status values: 6 ta holat (`raw.order_status_events`).
  - anomaly/missing days/category mapping/fx checks: audit fayllarida saqlangan.
- **Leakage nazorati:** vaqt bo'yicha split, testda faqat train cutoffgacha ma'lumot; lag/trend faqat o'tmishdan; random split yo'q.

## 3. EDA xulosalari
- **Fayllar:** `reports/eda_weekly_gmv.csv`, `reports/eda_full.json`.
- **Yillik GMV:** 2024 = 1.38e11, 2025 = 4.49e11, 2026 (qisman) = 2.75e11.
- **Kategoriya ulushi:** Elektronika ~42% (dominant), Kitoblar ~0.07% (eng kichik).
- **Mavsumiylik:** 11-hafta/Black Friday atrofida uplift; dekabr-yanvar yuqori; yoz oylarida pasayish.
- **11.11:** marketing calendar va weekly profile asosida noyabr 2-haftasi sezilarli yuqori.

## 4. Feature engineering
- **Laglar:** GMV va orders uchun lag 1/4/8/13.
- **Trend:** 4 haftalik rolling slope (`trend_slope`).
- **Kalendar:** `month`, `is_black_friday`.
- **Kampaniya:** `discount_depth` (marketing_calendar), kampaniya flag (sintetik/merge).
- **Target transform:** GMV uchun `log1p`, predictda `expm1`.

## 5. Backtest
- **Fold 1:** train < 2024-09-29, test 2024-09-30..2024-11-24, score = **0.21839** (WAPE_GMV 0.21045, WAPE_ORD 0.23030, n=80).
- **Fold 2:** train < 2025-09-28, test 2025-09-29..2025-11-23, score = **0.03730** (WAPE_GMV 0.00024, WAPE_ORD 0.09288, n=80).
- **Izoh:** Fold 2 juda past (baseline last-4-week avg o'sha davrga mos tushgan); Fold 1 barqarorlikni ko'rsatadi. Yakuniy model tanlovida Fold 1 va Fold 2 ko'rib chiqildi.

## 6. Modellar va runlar
| Run | Model | Score | WAPE_GMV | WAPE_ORD | Status |
|---:|---|---:|---:|---:|---|
| 38 | baseline_sql v1 | 0.179018 | 0.158258 | 0.210158 | below_pass |
| 39 | lgbm_v1 | 908.07 | 0.232332 | - | below_pass |
| 40 | lgbm_v2 | 0.562163 | 0.232332 | 1.056908 | below_pass |
| 41 | lgbm_v3 | 0.247498 | 0.232332 | 0.270246 | below_pass |
| 42 | lgbm_v3+log1p | 0.224784 | 0.194476 | 0.270246 | below_pass |
| 44 | lgbm_final v1 | 0.224784 | 0.194476 | 0.270246 | below_pass |

**Eng yaxshi:** run 42/44 (GMV log1p + orders LightGBM) — GMV WAPE 0.1945, score 0.2248. Baseline (0.1790) va pass (0.155) ga yetilmadi; log-transform GMV WAPEni 0.232 → 0.1945 ga tushirdi.

## 7. Final forecast va stsenariylar
- **Final horizon fayli:** `reports/final_forecasts.json` (2026-09-28..2026-11-22, 88 qator).
- **Bazaviy jami:** GMV 82,769,246,354, orders 89,017.39.
- **11.11/noyabr haftalari:** noyabr GMV 30,978,657,830 (36.4% ulush), noyabr orders 34,168.02. Tafsilot: `reports/scenarios_11_11.json`.
- **Budget ±20% stsenariy (taxminiy elastiklik):**
  - **+20% budget:** GMV 89,390,786,062 (+8%), orders 93,468.26 (+5%).
  - **-20% budget:** GMV 76,147,706,645 (-8%), orders 84,566.52 (-5%).
  - *Assumption:* budget o'zgarishi marketing-driven demandga ta'sir qiladi; elastikliklar soddalashtirilgan.

## 8. Monitoring va xatarlar
- **Drift:** kategoriya ulushi va hafta profili o'zgarishi; yangi kampaniya/chegirma rejimi.
- **Data quality:** duplicate order lines (4,667) dedup; status eventlar; timezone (Asia/Tashkent).
- **Risk:** 11.11 va Black Friday promo intensivligi; outlier haftalar; yangi L1 (Avto tovarlar) qisqa tarix.

## 9. Repro / ishga tushirish
```powershell
# 1) muhit
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2) ma'lumot eksport (DB kerak)
python export_data.py

# 3) audit / eda / backtest
python scripts/run_audits.py
python scripts/eda.py
python scripts/eda_full.py
python scripts/backtest.py

# 4) final submit (DB + eval.score_run)
python scripts/final_submit.py

# 5) stsenariylar
python scripts/scenario_11_11.py

# 6) testlar
python -m pytest tests -q
```

## 10. Yakuniy holat
- **Bajarildi:** repo, export, audit, EDA, backtest (2 fold), ML iteratsiyalari, final run (44), final forecast fayli, 11.11 tahlili, budget ±20% stsenariylar, testlar (9 passed), hisobot.
- **Chegara holati:** eng yaxshi score 0.2248 (`below_pass`), pass 0.155 ga yetilmadi. Keyingi iteratsiya uchun: kategoriya-bo'yicha model, Prophet/ETS ensemble, richer campaign/holiday features, target encoding, outlier handling.
- **Artefaktlar:** `reports/runs/*.json`, `reports/final_forecasts.json`, `reports/scenarios_11_11.json`, `reports/backtest_results.json`, `reports/audit/*.json`, `notebooks/final_model_test.ipynb`.
