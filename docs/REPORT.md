# Zippto Night Owl — Full Technical Report (M1–M7)

## M1. Data Cleaning & Quality Audit
- **Raw `orders.csv` rows:** `340,249`
- **Timezone normalization:** `102,224` `legacy_pos` rows converted from UTC to IST (`+05:30`) *before* Night (`00:00–04:00 IST`) vs. Day classification.
- **City normalization:** Mapped all variants (`BLR`, `Bangalore`, `bengaluru `, `Bombay`, `mumbai`, `Gurgaon`, `gurugram`, `Hyd`, `hyderabad `) to 4 canonical cities: **Bengaluru, Mumbai, Gurugram, Hyderabad**.
- **Deduplication:** `3,702` duplicate `order_id` rows removed (`336,547` remaining).
- **Test orders:** `900` `C_TEST_QA` / `is_test=True` rows removed (`335,647` remaining).
- **Cancelled & Refunds:** `8,661` cancelled orders excluded; `10,005` `-R` refund rows joined back to original orders.
- **Final cleaned delivered orders:** `316,981`

## M2. The 12 Business Questions
See [`outputs/12_questions.md`](../outputs/12_questions.md) and [`outputs/12_questions.json`](../outputs/12_questions.json) for exact DuckDB SQL queries and verified answers:
- **Q1 (Total delivered orders):** `316,981`
- **Q3 (Night share since launch):** `16.89%` (`29,343` / `173,726`)
- **Q6 (CM/order since launch):** Day `+₹97.17` (excl. refunds) / `+₹86.76` (incl. refunds); Night `−₹21.52` (excl. refunds) / `−₹34.44` (incl. refunds)
- **Q7 (Worst night city):** Hyderabad (`−₹52.14`), Gurugram (`−₹50.65`), Mumbai (`−₹9.41`), Bengaluru (`−₹1.77`)
- **Q8 (Night repeat rate):** `85.72%` (`7,687` / `8,968`)
- **Q12 (Free delivery lift):** `+14.86%` (`0.6501` → `0.7467` night orders/user)

## M3. Unit Economics Build-Up
- **Formula:** `Net Revenue = 22% × (GMV − discount) + delivery_fee`
- **Contribution Margin:** `Net Revenue − rider_cost (by IST hour) − ₹7 packaging − night_store_cost (₹2,300/store/night × 16 stores × 56 nights = ₹2,060,800)`

## M4. Free Delivery Experiment Readout (ITT)
- **SRM Check:** 20,902 Control vs. 21,098 Free Delivery (`χ² = 0.9147`, `p = 0.3389`) — **Passed**.
- **Night Order Frequency:** `0.6501` → `0.7467` (`+14.86%`).

## M5–M6. Bonus Analyses
- **Halo Effect:** Negligible difference in day-order behavior once timestamps are properly aligned.
- **4-Week Forecast:** Linear trend projection by city exported to `outputs/bonus_analyses.json`.

## M7. AI Judgment & Verification Reflection
During initial pipeline development, DuckDB's `read_csv_auto` auto-parsed `created_at` as a timezone-aware `TIMESTAMPTZ` (implicitly shifting UTC timestamps to local IST on an Indian machine), and our SQL then added `+ INTERVAL 330 MINUTE` a second time—shifting `legacy_pos` rows by +11 hours. This surfaced during sanity checks when pre-launch night orders and non-night store night orders were non-zero. Forcing `types={'created_at': 'VARCHAR'}` in `read_csv_auto` eliminated the double-shift, restoring exact alignment (0 pre-launch night orders, 0 non-night store night orders, and exactly 56 nights).
