## Natijalar (`team_g8`)

- **Eng yaxshi natija:** `score = 0.224784` (`Run 44` / `Run 42`, `coverage = 1.0`).
- **Xatoliklar (WAPE):** GMV xatosi `0.194476`, buyurtmalar (`orders`) xatosi `0.270246` (metrika: `0.6 * WAPE(GMV) + 0.4 * WAPE(orders)`).
- **Maqsad bilan solishtirma:** baseline (`Run 38`) `0.179018`, pass chegarasi `≤ 0.155`, a’lo natija `≤ 0.135`. GMV bo‘yicha `log1p` transformatsiya xatoni kamaytirdi, lekin `orders` xatosi yuqori bo‘lib qolgani uchun yakuniy ball pass chegarasiga yetmadi.
- **Yakuniy prognoz (`2026-09-28..2026-11-22`, 8 hafta, 88 qator):**
  - **Bazaviy:** GMV `82.77B`, Orders `89,017` (shundan noyabr / `11.11` ulushi: GMV `30.98B` / `~37.4%`, Orders `34,168`).
  - **Budget +20%:** GMV `89.39B` (`+8%`), Orders `93,468` (`+5%`).
  - **Budget -20%:** GMV `76.15B` (`-8%`), Orders `84,567` (`-5%`).
- **Holat:** to‘liq pipeline tayyor, artefaktlar saqlangan, avtomatik testlardan **9 tasi muvaffaqiyatli (`9 passed`)**[cite: 1, 2, 3].
