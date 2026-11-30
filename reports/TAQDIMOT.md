# T2 GMV Forecast — Taqdimot matni (team_g8)

**Davomiylik:** ~10 daqiqa  
**Fayl:** `reports/T2_taqdimot_team_g8.pptx`

## Slayd 1 — Kirish
**Sarlavha:** T2 — E-commerce haftalik GMV prognozi  
**Matn:** team_g8 | Said Shuayb | Metrika: score = 0.6·WAPE(GMV) + 0.4·WAPE(orders)  
**Nutq:** Biz T2 topshirig‘i bo‘yicha L1 kategoriya kesimida 8 haftalik GMV va buyurtmalar sonini prognoz qildik.

## Slayd 2 — Muammo va maqsad
- 12 L1 kategoriya, 8 hafta, 96 kalit (TZ). Real DB round 2: 11 L1 × 8 hafta = 88 kalit.
- Test davri (round 2): 2026-07-20..2026-09-13, as_of=2026-07-13.
- Metrika: `score = 0.6*WAPE(GMV) + 0.4*WAPE(orders)`. Pass ≤ 0.155, A’lo ≤ 0.135.
- Baseline: 0.179018.
**Nutq:** Bizning maqsadimiz baseline’dan yaxshiroq va pass chegarasiga yaqin/kichik score olish edi.

## Slayd 3 — Ma’lumot va audit
- DB: `ml_t2_sales_ecom @ 10.20.9.24:5434`, export `data/raw/*.csv.gz`.
- Hajm: orders 724,652; order_items 1,163,380; products 1,906; L1 11.
- Audit: duplicate order lines 4,667; duplicate orders 0; status/fx/mapping tekshirildi.
- Leakage nazorati: time-based split, laglar faqat o‘tmishdan, testda future ishlatilmagan.
**Nutq:** Avval ma’lumot sifatini tekshirdik, keyin feature qurishda leakage’ni oldini oldik.

## Slayd 4 — EDA
- Yillik GMV: 2024 1.38e11, 2025 4.49e11, 2026 (qisman) 2.75e11.
- Eng katta kategoriya: Elektronika (~42%).
- Mavsumiylik: 11.11/noyabr va yil oxiri yuqori; yozda pasayish.
**Nutq:** EDA bizga mavsumiylik va kategoriya ta’sirini ko‘rsatdi, modelga calendar/discount featurelar shu sabab qo‘shildi.

## Slayd 5 — Feature va model
- Featurelar: lag 1/4/8/13 (GMV, orders), 4-haftalik trend slope, month, is_black_friday, discount_depth.
- Model: LightGBM; GMV `log1p` + `expm1`; orders alohida model.
- Validatsiya: 2 fold time-based backtest.
**Nutq:** GMVni log-transform qilish katta qiymatli outlierlar ta’sirini kamaytirdi.

## Slayd 6 — Backtest
- Fold 1 (2024-09-30..2024-11-24): score 0.21839.
- Fold 2 (2025-09-28..2025-11-23): score 0.03730.
- Xulosa: ba’zi davrlarda juda yaxshi, ba’zi davrlarda barqarorlik yetarli emas.
**Nutq:** Fold 2 past chiqishi baseline o‘sha davrga mos tushganini ko‘rsatadi; barqarorlik uchun ensemble kerak.

## Slayd 7 — DB run natijalari
| Run | Model | Score | WAPE GMV | WAPE Orders | Status |
|---:|---|---:|---:|---:|---|
| 38 | baseline_sql | 0.179018 | 0.158258 | 0.210158 | below_pass |
| 41 | lgbm_v3 | 0.247498 | 0.232332 | 0.270246 | below_pass |
| 42 | lgbm_v3+log1p | 0.224784 | 0.194476 | 0.270246 | below_pass |
| 44 | lgbm_final | 0.224784 | 0.194476 | 0.270246 | below_pass |

**Nutq:** Log1p GMV WAPEni sezilarli yaxshiladi, lekin orders WAPE yuqori bo‘lib qoldi va umumiy score passga yetmadi.

## Slayd 8 — Final forecast, 11.11, Budget ±20%
- Final forecast: `reports/final_forecasts.json` (2026-09-28..2026-11-22, 88 qator).
- Bazaviy: GMV 82.77B, Orders 89,017.
- Noyabr: GMV 30.98B (~37.4%), Orders 34,168.
- Budget +20%: GMV 89.39B (+8%), Orders 93,468 (+5%).
- Budget -20%: GMV 76.15B (-8%), Orders 84,567 (-5%).
**Nutq:** Budget stsenariylari soddalashtirilgan elastiklik assumption asosida berilgan.

## Slayd 9 — Xatarlar va keyingi qadamlar
- Xatarlar: 11.11 promo, outlier haftalar, yangi kategoriya qisqa tarix, duplicate lines.
- Monitoring: drift, data quality, campaign calendar.
- Keyingi qadam: kategoriya-bo‘yicha model, ensemble, holiday/campaign features, orders tuning.
**Nutq:** Model passga yetmagan bo‘lsa ham pipeline to‘liq va takrorlanadigan.

## Slayd 10 — Xulosa
- To‘liq pipeline tayyor va artefaktlar mavjud.
- Eng yaxshi DB score: 0.224784 (run 44), coverage 1.0.
- Testlar: 9 passed. Repo: `C:\Users\hp\Desktop\T2-gmv-forecast`.
**Nutq:** Savollarga tayyorman: ayniqsa orders WAPE va keyingi iteratsiya rejasi haqida.
