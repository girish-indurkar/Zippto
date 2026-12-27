# Zippto Night Owl: are night orders making or losing money?

Live dashboard: https://zippto-night-delivery-service.streamlit.app/
Repository: https://github.com/girish-indurkar/Zippto

## CFO decision memo
**To:** Chief Financial Officer
**From:** Girish Indurkar
**Date:** 27 December 2026

### Decision
**End free delivery now. Stop night delivery in Gurugram and Hyderabad. Keep Bengaluru and Mumbai only as a 4-week trial with a stop rule.**

### Evidence (8 weeks since launch)
1. **Nights lose money.** Contribution margin is -Rs 21.52 per night order (-Rs 6.32 lakh in total), against +Rs 97.17 by day. All four cities are negative.
2. **Free delivery does not pay.** Night orders per user rose 14.85%, but night margin per user (before store cost) fell Rs 12.48 (95% CI Rs 10.80 to 14.16).
3. **The lift faded.** Weekly lift fell from about 37% in week 1 to about 0% in week 8.

### Stop rule
A trial city continues only if it averages at least 48 night orders per store-night (estimated break-even after refunds, with no free delivery). Current estimates are about 42 for Bengaluru and 37 for Mumbai, so the target is a real gap.

### Risks
- Only 8 weeks of data: habits and seasonality are unknown.
- No control group for the night launch itself: night economics are accounting, not causal.
- The break-even without free delivery is an estimate that assumes users behave like the control group.
- Savings from closing assume the Rs 2,300 store-night cost is fully avoidable.

## M1. Data quality
| Issue | Rows affected | Fix | Before / after |
|---|---|---|---|
| City spellings | 102,359 | Trim, lower-case, map to 4 names | 13 spellings to 4 |
| UTC timestamps (legacy_pos) | 102,224 | Read as text, add 5h30 once | Mixed to IST |
| Duplicate order_id rows | 3,702 (1,133 exact copies) | Keep one row per order_id | 340,249 to 336,547 |
| Test orders | 900 | Drop is_test or C_TEST_QA | 336,547 to 335,647 |
| Refunds as negative rows | 10,005 | Attach to original order, not counted as orders | Reduces net GMV |
| Cancelled orders | 8,661 | Exclude | 316,981 delivered orders remain |

## M2. Unit economics
Net revenue = 22% x (GMV - discount) + delivery fee. CM = net revenue - rider cost by hour - Rs 7 packaging - night store cost.
Store cost is Rs 2,300 x 16 stores x 56 nights, allocated to each city's night orders. Refunds are not deducted unless stated.
Night orders are **not** margin-positive.

CM per order (Rs) by hour band and city:

| band | Bengaluru | Gurugram | Hyderabad | Mumbai |
|---|---|---|---|---|
| 00-04 night | -1.77 | -50.65 | -52.14 | -9.41 |
| 06-12 | 97.7 | 98.12 | 96.94 | 97.62 |
| 12-17 | 99.5 | 99.33 | 98.11 | 98.39 |
| 17-22 | 96.97 | 98.04 | 97.99 | 97.74 |
| 22-24 | 88.85 | 90.26 | 91.37 | 90.41 |

| City | Orders per store-night now | Break-even now | Est. orders without free delivery | Break-even without free delivery | Same, after refunds | Est. CM/order | Est. CM/order after refunds |
|---|---|---|---|---|---|---|---|
| Bengaluru | 45.0 | 46.6 | 41.8 | 37.2 | 47.8 | 6.85 | -6.85 |
| Mumbai | 40.1 | 47.9 | 37.3 | 37.1 | 47.5 | 0.23 | -13.29 |
| Gurugram | 23.4 | 48.2 | 21.8 | 37.7 | 48.6 | -44.6 | -58.33 |
| Hyderabad | 22.6 | 46.3 | 21.0 | 36.3 | 43.1 | -46.12 | -56.02 |

The "without free delivery" columns are estimates: they assume every user orders as often, and earns the same margin, as the control group did.

## M3. The 12 business questions
| Q | Question | Answer |
|---|---|---|
| 1 | Delivered orders | 316,981 |
| 2 | Net GMV by city | Bengaluru Rs 32,123,771.74; Mumbai Rs 29,164,027.49; Gurugram Rs 17,017,372.66; Hyderabad Rs 16,815,852.52 |
| 3 | Night share | 16.89% |
| 4 | AOV | Day Rs 575.3; Night Rs 475.08 |
| 5 | On-time % | Day 66.58%; Night 80.31% |
| 6 | CM per order | Day Rs 97.17 (after refunds 86.76); Night Rs -21.52 (after refunds -34.44) |
| 7 | Worst night city | Hyderabad (Rs -52.14) |
| 8 | Night repeat rate | 85.72% |
| 9 | Refund rate | Day 1.81%; Night 2.72% |
| 10 | Duplicates removed | 3,702 |
| 11 | UTC raw rows | 102,224 |
| 12 | Experiment | Free 0.7467, control 0.6501, lift 14.85% |

### Queries
**Q1**
```sql
SELECT COUNT(*) AS total_delivered_orders FROM delivered_orders;
```

**Q2**
```sql
SELECT city, ROUND(SUM(net_gmv), 2) AS net_gmv, COUNT(*) AS orders
FROM delivered_orders
WHERE is_since_launch
GROUP BY city
ORDER BY net_gmv DESC;
```

**Q3**
```sql
SELECT
    COUNT(*) AS total_orders_since_launch,
    SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) AS night_orders,
    ROUND(100.0 * SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_share_pct
FROM delivered_orders
WHERE is_since_launch;
```

**Q4**
```sql
SELECT window_type, ROUND(AVG(gmv), 2) AS avg_order_value_gmv
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
```

**Q5**
```sql
SELECT window_type, ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
```

**Q6**
```sql
WITH base AS (
    SELECT
        window_type,
        COUNT(*) AS orders,
        SUM(net_revenue - rider_cost_per_order - packaging_cost) AS cm_before_store_cost,
        SUM(net_revenue - rider_cost_per_order - packaging_cost - refunded_gmv) AS cm_incl_refunds_before_store
    FROM delivered_orders
    WHERE is_since_launch
    GROUP BY window_type
)
SELECT
    window_type,
    orders,
    ROUND(CASE WHEN window_type = 'Night' THEN (cm_before_store_cost - 2060800.0) / orders ELSE cm_before_store_cost / orders END, 2) AS cm_per_order_excl_refunds,
    ROUND(CASE WHEN window_type = 'Night' THEN (cm_incl_refunds_before_store - 2060800.0) / orders ELSE cm_incl_refunds_before_store / orders END, 2) AS cm_per_order_incl_refunds
FROM base
ORDER BY window_type;
```

**Q7**
```sql
WITH city_stores AS (
    SELECT city, COUNT(*) * 56 * 2300.0 AS store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
),
city_orders AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(net_revenue - rider_cost_per_order - packaging_cost) AS cm_before_store
    FROM delivered_orders
    WHERE is_since_launch AND window_type = 'Night'
    GROUP BY city
)
SELECT
    o.city,
    o.night_orders,
    ROUND((o.cm_before_store - s.store_cost) / o.night_orders, 2) AS cm_per_night_order
FROM city_orders o
JOIN city_stores s ON o.city = s.city
ORDER BY cm_per_night_order ASC;
```

**Q8**
```sql
WITH cust_night AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE is_since_launch AND window_type = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_night_customers,
    ROUND(100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_rate_pct
FROM cust_night;
```

**Q9**
```sql
SELECT
    window_type,
    ROUND(SUM(refunded_gmv), 2) AS refunded_gmv,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(100.0 * SUM(refunded_gmv) / SUM(gmv), 2) AS refund_rate_pct
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
```

**Q10**
```sql
SELECT (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM deduped_orders) AS duplicates_removed;
```

**Q11**
```sql
SELECT COUNT(*) AS utc_raw_rows FROM raw_orders WHERE source_system = 'legacy_pos';
```

**Q12**
```sql
WITH user_night AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COUNT(d.order_id) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN delivered_orders d
        ON e.customer_id = d.customer_id
       AND d.is_since_launch
       AND d.window_type = 'Night'
    GROUP BY e.customer_id, e.experiment_group
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 4) AS night_orders_per_user
FROM user_night
GROUP BY experiment_group
ORDER BY experiment_group;
```

## M4. Experiment readout
Randomisation: 20,902 control and 21,098 free delivery (sample-ratio p = 0.34). Pre-launch orders per user are balanced (p = 0.83).
Intention-to-treat, per assigned user. CM is before the fixed store cost.

| Metric | Control | Free delivery | Difference | 95% CI | p |
|---|---|---|---|---|---|
| Night conversion (share of users) | 0.2118 | 0.2153 | 0.0035 | -0.0043 to 0.0114 | 0.38 |
| Night orders per user | 0.6501 | 0.7467 | 0.0966 | 0.0670 to 0.1262 | 1.7e-10 |
| Night AOV (Rs) | 474.54 | 475.54 | 0.99 | -4.21 to 6.19 | 0.71 |
| Night CM per user, before store cost (Rs) | 40.2984 | 27.8211 | -12.4774 | -14.1554 to -10.7993 | 5.5e-48 |
| All-day CM per user, before store cost (Rs) | 371.8357 | 364.3706 | -7.465 | -13.7720 to -1.1580 | 0.02 |
| All-day orders per user | 4.0714 | 4.2006 | 0.1292 | 0.0635 to 0.1949 | 0.00012 |

Night orders rose, night conversion did not clearly change, and margin per user fell.

Weekly lift in night orders (novelty check):

| Week | Lift % | CI low % | CI high % |
|---|---|---|---|
| 1 | 36.6 | 28.0 | 45.1 |
| 2 | 27.2 | 18.9 | 35.5 |
| 3 | 12.0 | 4.3 | 19.8 |
| 4 | 14.4 | 6.5 | 22.4 |
| 5 | 10.2 | 2.3 | 18.1 |
| 6 | 12.5 | 4.7 | 20.3 |
| 7 | 7.5 | -0.4 | 15.3 |
| 8 | -0.0 | -7.5 | 7.4 |

The lift shrinks over the 8 weeks, so the average lift overstates what would last.

## M5. Dashboard
Streamlit app: https://zippto-night-delivery-service.streamlit.app/

Pages: Overview, Night vs Day, Drill-down, Unit economics, Customers, Experiment, Forecast and day orders, 12 questions, Data quality, CFO memo, Documents, Ask the data. Slicers: period, city, night or day, hour band, week, experiment group, refunds. Drill-down goes from city to store to week.

## Bonus analyses
**Day orders.** Night users' change in day orders minus other users' change: -0.053 (95% CI -0.114 to 0.008, p = 0.09). Observational, not causal.

**Forecast.** Trained on weeks 1-6, tested on weeks 7-8:

| City | Linear trend error % | Flat average error % |
|---|---|---|
| Bengaluru | 4.3 | 4.0 |
| Gurugram | 3.1 | 3.4 |
| Hyderabad | 2.9 | 3.9 |
| Mumbai | 5.5 | 0.7 |

The forecast uses the average of the last 4 weeks, with a rough range of 2 standard deviations:

| City | Forecast night orders per week (weeks 9-12) | Low | High |
|---|---|---|---|
| Bengaluru | 1211 | 1161 | 1261 |
| Gurugram | 642 | 602 | 681 |
| Hyderabad | 613 | 574 | 652 |
| Mumbai | 1104 | 1042 | 1167 |

## Limitations
- Margin excludes refunds unless stated. With refunds deducted the night figure is -Rs 34.44 per order.
- Night economics have no control group; only the delivery-fee waiver was randomised.
- Weekly lift estimates are noisy and arms may share riders and stores.
- The forecast is a simple 4-week average with a rough range.
- "Ask the data" depends on an external AI model; its commentary should be checked against the query result.

## M6. CFO decision memo

### Decision
**End free delivery now. Stop night delivery in Gurugram and Hyderabad. Keep Bengaluru and Mumbai only as a 4-week trial with a stop rule.**

### Evidence (8 weeks since launch)
1. **Nights lose money.** Contribution margin is -Rs 21.52 per night order (-Rs 6.32 lakh in total), against +Rs 97.17 by day. All four cities are negative.
2. **Free delivery does not pay.** Night orders per user rose 14.85%, but night margin per user (before store cost) fell Rs 12.48 (95% CI Rs 10.80 to 14.16).
3. **The lift faded.** Weekly lift fell from about 37% in week 1 to about 0% in week 8.

### Stop rule
A trial city continues only if it averages at least 48 night orders per store-night (estimated break-even after refunds, with no free delivery). Current estimates are about 42 for Bengaluru and 37 for Mumbai, so the target is a real gap.

### Risks
- Only 8 weeks of data: habits and seasonality are unknown.
- No control group for the night launch itself: night economics are accounting, not causal.
- The break-even without free delivery is an estimate that assumes users behave like the control group.
- Savings from closing assume the Rs 2,300 store-night cost is fully avoidable.

## M7. AI judgment
AI was used for pipeline code, the dashboard, report drafting and review.

| What went wrong | How it was caught | Fix |
|---|---|---|
| UTC timestamps were converted to IST twice, so night share showed 20.31% instead of 16.89% | Night orders appeared before launch and at non-night stores | Read timestamps as text and add 5h30 once |
| The same bug produced a false "night users order more by day" effect | Re-run after the timestamp fix | Effect is about zero |
| An incomplete ninth week pulled the forecast down | AI-assisted review | Disappeared with the timestamp fix |
| Dashboard margin left out night store cost, so night looked profitable | AI-assisted review against question 6 | Store cost allocated by city and week |

Checks: the 12 answers were recomputed separately in pandas by the AI assistant.

**What I checked myself:** 
- I reviewed the SQL queries used for the 12 business questions.
- I tested the dashboard pages, filters and night mode.
- I tested the "Ask the data" API connection and checked the fixes for its errors.
- I found that the Documents page was not showing its files and that one download crashed because a PDF was missing, and had both fixed.
- I found that night mode was hard to read and had the colours and chart contrast improved.