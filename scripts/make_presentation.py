from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

ROOT = Path('/Users/hp/Desktop/T2-gmv-forecast')
out = ROOT / 'reports/T2_taqdimot_team_g8.pptx'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

def add_title_slide(title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle

def add_bullets(title, bullets, notes=None):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    tf = slide.shapes.placeholders[1].text_frame
    tf.clear()
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = b
        p.font.size = Pt(24 if len(bullets) <= 6 else 20)
        p.level = 0
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide

add_title_slide(
    'T2 — E-commerce haftalik GMV prognozi',
    'team_g8 | Said Shuayb | 2026-11-30\nMetrika: score = 0.6·WAPE(GMV) + 0.4·WAPE(orders)'
)

add_bullets('1. Muammo va maqsad', [
    '12 ta L1 kategoriya uchun 8 haftalik GMV va buyurtmalar sonini prognoz qilish (TZ: 2026-09-28..2026-11-22, 96 kalit).',
    'Real DB round 2: 11 L1 × 8 hafta = 88 kalit, test 2026-07-20..2026-09-13, as_of=2026-07-13.',
    'Asosiy metrika: score = 0.6·WAPE(GMV) + 0.4·WAPE(orders). Pass ≤ 0.155, A’lo ≤ 0.135.',
    'Baseline (oxirgi 4 hafta o‘rtachasi): score ~0.179018 (round 2).',
], notes='Qisqa kirish: nima prognoz qilinadi, qaysi metrika, qaysi davr.')

add_bullets('2. Ma’lumot va audit', [
    'Manba: PostgreSQL ml_t2_sales_ecom (10.20.9.24:5434), export → data/raw/*.csv.gz.',
    'Hajmlar: orders 724,652; order_items 1,163,380; products 1,906; L1 11 ta; marketing/holidays/fx/status mavjud.',
    'Audit: duplicate order lines 4,667; duplicate orders 0; statuslar tekshirildi; TZ Asia/Tashkent.',
    'Leakage nazorati: faqat time-based split, lag/trend faqat o‘tmishdan, testda haqiqiy future ishlatilmagan.',
], notes='Audit natijalarini reports/audit/*.json dan ko‘rsatish mumkin.')

add_bullets('3. EDA xulosalari', [
    'Yillik GMV: 2024 = 1.38e11, 2025 = 4.49e11, 2026 (qisman) = 2.75e11 — o‘sish trendi bor.',
    'Kategoriya ulushi: Elektronika ~42% (dominant), Kitoblar ~0.07% (kichik).',
    'Mavsumiylik: noyabr/11.11 va dekabr-yanvar yuqori; yozda pasayish.',
    '11.11 haftasi forecast oynasida sezilarli GMV ulushiga ega (noyabr ~37.4%).',
], notes='Grafiklar: eda_full.json va notebookdan.')

add_bullets('4. Feature engineering va model', [
    'Featurelar: lag 1/4/8/13 (GMV, orders), 4-hafta rolling trend slope, month, is_black_friday, discount_depth.',
    'Model: LightGBM. GMV uchun log1p transform → predictda expm1; orders uchun alohida LightGBM.',
    'Validatsiya: time-based backtest, 2 fold. Random split ishlatilmagan.',
    'Pipeline: export → audit/EDA → backtest → train/predict → eval.score_run → report.',
], notes='Kod: src/features.py, src/train.py, scripts/final_submit.py.')

add_bullets('5. Backtest natijalari', [
    'Fold 1: train < 2024-09-29, test 2024-09-30..2024-11-24 → score 0.21839 (WAPE_GMV 0.21045, WAPE_ORD 0.23030).',
    'Fold 2: train < 2025-09-28, test 2025-09-29..2025-11-23 → score 0.03730 (WAPE_GMV 0.00024, WAPE_ORD 0.09288).',
    'Xulosa: model mavsumiy/barqaror davrlarda yaxshi, lekin murakkab shiftlarda yaxshilash kerak.',
    'Backtest artefakt: reports/backtest_results.json.',
], notes='Fold 2 juda past — baseline o‘sha davrga mos tushganini tushuntiring.')

add_bullets('6. DB run natijalari (eval.score_run)', [
    'Run 38 baseline_sql: score 0.179018, WAPE_GMV 0.158258, WAPE_ORD 0.210158 — below_pass.',
    'Run 41 lgbm_v3: score 0.247498, WAPE_GMV 0.232332, WAPE_ORD 0.270246 — below_pass.',
    'Run 42 lgbm_v3+log1p: score 0.224784, WAPE_GMV 0.194476, WAPE_ORD 0.270246 — below_pass.',
    'Run 44 lgbm_final: score 0.224784, WAPE_GMV 0.194476, WAPE_ORD 0.270246 — below_pass (eng yaxshi GMV WAPE).',
], notes='Log1p GMV WAPEni 0.232 dan 0.1945 ga tushirdi, lekin orders WAPE hali yuqori.')

add_bullets('7. Final forecast, 11.11 va Budget ±20%', [
    'Final forecast: reports/final_forecasts.json — 2026-09-28..2026-11-22, 88 qator.',
    'Bazaviy jami: GMV 82.77B, Orders 89,017. Noyabr ulushi: GMV 30.98B (~37.4%), Orders 34,168.',
    'Budget +20% (taxminiy elastiklik): GMV 89.39B (+8%), Orders 93,468 (+5%).',
    'Budget -20%: GMV 76.15B (-8%), Orders 84,567 (-5%). Artefakt: reports/scenarios_11_11.json.',
], notes='Elastiklik assumption ekanini ayting: marketing budget -> demand.')

add_bullets('8. Xatarlar va keyingi qadamlar', [
    'Xatarlar: 11.11 promo intensivligi, outlier haftalar, yangi L1 qisqa tarix, duplicate lines (4667).',
    'Monitoring: kategoriya ulushi drift, WAPE drift, data quality checks, campaign calendar yangilanishi.',
    'Keyingi yaxshilash: kategoriya-bo‘yicha model/ensemble, richer holiday/campaign features, outlier handling, orders modelni alohida tuning.',
    'Maqsad: score ≤ 0.155 (pass), ideal ≤ 0.135 (a’lo).',
], notes='Halol yakun: hozir passga yetilmadi, lekin pipeline to‘liq va takrorlanadigan.')

add_bullets('9. Xulosa', [
    'To‘liq pipeline qurildi: DB export → audit → EDA → backtest → ML → eval.score_run → final forecast.',
    'Eng yaxshi natija: run 44, score 0.224784, WAPE_GMV 0.194476, WAPE_ORD 0.270246, coverage 1.0.',
    'Artefaktlar: reports/REPORT.md, runs/*.json, final_forecasts.json, scenarios_11_11.json, notebook.',
    'Repo: C:\\Users\\hp\\Desktop\\T2-gmv-forecast | Testlar: 9 passed.',
], notes='Savol-javobga tayyor bo‘ling: nima uchun orders WAPE yuqori, nima o‘zgartiriladi.')

prs.save(out)
print('SAVED', out)
