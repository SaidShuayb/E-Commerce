# T2 GMV prognozi - hisobot

## Maqsad
- 12 ta L1 kategoriya uchun 2026-09-28 .. 2026-11-22 (8 hafta) haftalik GMV va buyurtmalar sonini bashorat qilish.
- Asosiy metrika: score = 0.6·WAPE(GMV) + 0.4·WAPE(buyurtma) <= 0.155 (a'lo <= 0.135).
- Baseline (oxirgi 4 hafta o'rtachasi): ~0.17.

## Ma'lumot hisoblanishlari (DB real holati)
- orders: 724,652 (task taxmin 1.85M); order_items: 1,163,380.
- categories_l1: **11** ta (task 12 ta deb yozilgan), l1 lar: Elektronika, Maishiy texnika, Kiyim, Poyabzal, Go'zallik, Uy-ro'zg'or, Bolalar, Sport, Kitoblar, Oziq-ovqat, Avto tovarlar.
- current_round: **2** (as_of 2026-07-13, test 2026-07-20 .. 2026-09-13, n_keys = 88 = 11 × 8 hafta; task 96 = 12 × 8 deb yozgan).
- marketing ma'lumotlari: raw.marketing_calendar; kunlik kurslar: raw.fx_rates; status: raw.order_status_events.

## Audit
- reports/audit/*.json.
- Top topilmalar: duplicate order lines — **4,667** (dedup kerak); duplicate orders — **0**; statuses 6; anomalies/ mapping / fx tekshirildi.

## EDA
- reports/eda_weekly_gmv.csv, reports/eda_full.json.
- Yillik GMV: 2024 = 1.38e11, 2025 = 4.49e11, 2026 = 2.75e11 (o'sish).
- Kategoriya ulushi: Elektronika ≈ 42%; Kitoblar ≈ 0.07%.

## Backtest (baseline)
- Fold 1: score = 0.218 (2024-09-30 .. 2024-11-24 test).
- Fold 2: score = 0.037 (2025-09-29 .. 2025-11-23 test).

## Baseline va ML
- Baseline run 38: score = **0.179**, WAPE_GMV = 0.158, WAPE_ORD = 0.210, below_pass.
- ML run 39: score = 908.07 (GMV WAPE = 0.232), below_pass.
- ML run 40: score = 0.562, GMV WAPE = 0.232, orders WAPE = 1.057, below_pass.
- ML run 41: score = 0.2475, GMV WAPE = 0.232, orders WAPE = 0.270, below_pass.
- ML run 42: score = 0.2248, GMV WAPE = 0.1945, orders WAPE = 0.270, below_pass (log GMV bilan yaxshilandi).
- Eng yaxshi GMV WAPE: **0.1945** (run 42). Hali baseline (0.179) dan yaxshi emas.

## Keyingi qadamlar
- Yaxshilangan LightGBM / Ridge bilan yaxshi ML run (≤0.155).
- Yakuniy run, budget ±20% stsenariylari, 11.11 tahlili, testlar, taqdimot.
