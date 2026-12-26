import json
import math
import os
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

OUT_DIR.mkdir(parents=True, exist_ok=True)

LAUNCH_TS = "2026-09-28 00:00:00"
NIGHT_START_HOUR = 0
NIGHT_END_HOUR = 4  # 00:00 to 03:59:59 IST


def wilson_ci(k: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def mean_ci(arr: np.ndarray, z: float = 1.959963984540054):
    n = len(arr)
    if n == 0:
        return (0.0, 0.0, 0.0)
    m = float(np.mean(arr))
    se = float(np.std(arr, ddof=1) / math.sqrt(n)) if n > 1 else 0.0
    return (m, m - z * se, m + z * se)


def run_pipeline():
    con = duckdb.connect(database=":memory:")

    with open(DATA_DIR / "cost_sheet.json", "r", encoding="utf-8") as f:
        cost_sheet = json.load(f)

    gross_margin_rate = float(cost_sheet["gross_margin_on_goods"])
    packaging_cost = float(cost_sheet["packaging_cost_per_order"])
    night_store_cost_per_night = float(cost_sheet["night_store_cost_per_store_per_night_inr"])

    # Load reference tables
    con.execute(f"CREATE TABLE stores AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'stores.csv').as_posix() }')")
    con.execute(f"CREATE TABLE customers AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'customers.csv').as_posix() }')")
    con.execute(f"CREATE TABLE riders AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'riders.csv').as_posix() }')")
    con.execute(f"CREATE TABLE experiment_assignment AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'experiment_assignment.csv').as_posix() }')")
    con.execute(f"CREATE TABLE cost_rider_by_hour AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'cost_rider_by_hour.csv').as_posix() }')")

    # 1. Raw orders (force created_at as VARCHAR to prevent DuckDB auto-timezone shifting)
    con.execute(f"CREATE TABLE raw_orders AS SELECT * FROM read_csv_auto('{ (DATA_DIR / 'orders.csv').as_posix() }', types={{'created_at':'VARCHAR'}})")
    raw_count = con.execute("SELECT COUNT(*) FROM raw_orders").fetchone()[0]
    utc_rows_count = con.execute("SELECT COUNT(*) FROM raw_orders WHERE source_system = 'legacy_pos'").fetchone()[0]

    # 2. Timezone fix (UTC -> IST +05:30 for legacy_pos) & City normalization
    con.execute("""
        CREATE TABLE normalized_orders AS
        SELECT
            order_id,
            customer_id,
            store_id,
            rider_id,
            CASE
                WHEN LOWER(TRIM(city)) IN ('bengaluru', 'bangalore', 'blr') THEN 'Bengaluru'
                WHEN LOWER(TRIM(city)) IN ('mumbai', 'bombay') THEN 'Mumbai'
                WHEN LOWER(TRIM(city)) IN ('gurugram', 'gurgaon') THEN 'Gurugram'
                WHEN LOWER(TRIM(city)) IN ('hyderabad', 'hyd') THEN 'Hyderabad'
                ELSE TRIM(city)
            END AS city,
            CASE
                WHEN source_system = 'legacy_pos' THEN
                    CAST(
                        STRPTIME(LEFT(REPLACE(CAST(created_at AS VARCHAR), 'T', ' '), 19), '%Y-%m-%d %H:%M:%S')
                        + INTERVAL 330 MINUTE
                        AS TIMESTAMP
                    )
                ELSE
                    CAST(LEFT(REPLACE(CAST(created_at AS VARCHAR), 'T', ' '), 19) AS TIMESTAMP)
            END AS created_at_ist,
            source_system,
            status,
            CAST(gmv AS DOUBLE) AS gmv,
            CAST(discount AS DOUBLE) AS discount,
            CAST(delivery_fee AS DOUBLE) AS delivery_fee,
            promo_code,
            CAST(promised_minutes AS DOUBLE) AS promised_minutes,
            CAST(delivered_minutes AS DOUBLE) AS delivered_minutes,
            CAST(is_test AS BOOLEAN) AS is_test
        FROM raw_orders
    """)

    # 3. Deduplication on order_id
    con.execute("""
        CREATE TABLE deduped_orders AS
        SELECT * EXCLUDE (rn)
        FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY created_at_ist) AS rn
            FROM normalized_orders
        )
        WHERE rn = 1
    """)
    after_dedup_count = con.execute("SELECT COUNT(*) FROM deduped_orders").fetchone()[0]
    duplicates_removed = raw_count - after_dedup_count

    # 4. Remove test orders (is_test = TRUE or customer_id = 'C_TEST_QA')
    con.execute("""
        CREATE TABLE non_test_orders AS
        SELECT *
        FROM deduped_orders
        WHERE NOT is_test AND customer_id != 'C_TEST_QA'
    """)
    after_test_count = con.execute("SELECT COUNT(*) FROM non_test_orders").fetchone()[0]
    test_orders_removed = after_dedup_count - after_test_count

    # 5. Separate cancelled, refunds (-R), and delivered orders
    cancelled_count = con.execute("SELECT COUNT(*) FROM non_test_orders WHERE status = 'CANCELLED'").fetchone()[0]
    refund_rows_count = con.execute("SELECT COUNT(*) FROM non_test_orders WHERE order_id LIKE '%-R' OR status = 'REFUNDED'").fetchone()[0]

    con.execute("""
        CREATE TABLE refunds_agg AS
        SELECT
            REGEXP_REPLACE(order_id, '-R$', '') AS orig_order_id,
            SUM(ABS(gmv)) AS refunded_gmv
        FROM non_test_orders
        WHERE order_id LIKE '%-R' OR status = 'REFUNDED'
        GROUP BY 1
    """)

    con.execute(f"""
        CREATE TABLE delivered_orders AS
        SELECT
            o.order_id,
            o.customer_id,
            o.store_id,
            o.rider_id,
            o.city,
            o.created_at_ist,
            EXTRACT('hour' FROM o.created_at_ist)::INT AS hour_ist,
            CASE
                WHEN EXTRACT('hour' FROM o.created_at_ist) >= {NIGHT_START_HOUR}
                 AND EXTRACT('hour' FROM o.created_at_ist) < {NIGHT_END_HOUR}
                THEN 'Night' ELSE 'Day'
            END AS window_type,
            CASE WHEN o.created_at_ist >= TIMESTAMP '{LAUNCH_TS}' THEN TRUE ELSE FALSE END AS is_since_launch,
            CAST(DATE_TRUNC('day', o.created_at_ist) AS DATE) AS order_date_ist,
            CAST(DATE_TRUNC('week', o.created_at_ist) AS DATE) AS order_week_ist,
            CASE
                WHEN o.created_at_ist >= TIMESTAMP '{LAUNCH_TS}'
                THEN FLOOR(DATEDIFF('day', TIMESTAMP '{LAUNCH_TS}', o.created_at_ist) / 7)::INT + 1
                ELSE NULL
            END AS launch_week,
            o.source_system,
            o.gmv,
            o.discount,
            o.delivery_fee,
            o.promo_code,
            o.promised_minutes,
            o.delivered_minutes,
            CASE WHEN o.delivered_minutes <= o.promised_minutes THEN TRUE ELSE FALSE END AS is_on_time,
            COALESCE(r.refunded_gmv, 0.0) AS refunded_gmv,
            (o.gmv - COALESCE(r.refunded_gmv, 0.0)) AS net_gmv,
            ({gross_margin_rate} * (o.gmv - o.discount) + o.delivery_fee) AS net_revenue,
            c.rider_cost_per_order,
            {packaging_cost} AS packaging_cost
        FROM non_test_orders o
        LEFT JOIN refunds_agg r ON o.order_id = r.orig_order_id
        LEFT JOIN cost_rider_by_hour c ON EXTRACT('hour' FROM o.created_at_ist)::INT = c.hour
        WHERE o.status = 'DELIVERED' AND o.order_id NOT LIKE '%-R'
    """)

    delivered_count = con.execute("SELECT COUNT(*) FROM delivered_orders").fetchone()[0]

    # Export delivered_orders.parquet
    con.execute(f"COPY delivered_orders TO '{(OUT_DIR / 'delivered_orders.parquet').as_posix()}' (FORMAT PARQUET)")

    # Save data quality summary
    dq_summary = {
        "raw_rows": int(raw_count),
        "utc_legacy_pos_rows_converted": int(utc_rows_count),
        "duplicates_removed": int(duplicates_removed),
        "after_dedup_rows": int(after_dedup_count),
        "test_orders_removed": int(test_orders_removed),
        "after_test_removal_rows": int(after_test_count),
        "cancelled_orders_excluded": int(cancelled_count),
        "refund_rows_joined": int(refund_rows_count),
        "final_delivered_orders": int(delivered_count),
        "canonical_cities": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    }
    with open(OUT_DIR / "data_quality_summary.json", "w", encoding="utf-8") as f:
        json.dump(dq_summary, f, indent=2)

    # Night store cost calculation: 16 night-enabled stores * 56 nights * 2300 = 2,060,800 INR
    night_enabled_stores = con.execute("SELECT COUNT(*) FROM stores WHERE night_enabled = TRUE").fetchone()[0]
    total_night_store_cost = night_enabled_stores * 56 * night_store_cost_per_night

    # ---------------------------------------------------------
    # 2. The 12 Business Questions
    # ---------------------------------------------------------
    q_sqls = {}
    q_results = {}

    q_sqls["Q1"] = "SELECT COUNT(*) AS total_delivered_orders FROM delivered_orders;"
    q_results["Q1"] = {"total_delivered_orders": int(con.execute(q_sqls["Q1"]).fetchone()[0])}

    q_sqls["Q2"] = """
SELECT city, ROUND(SUM(net_gmv), 2) AS net_gmv, COUNT(*) AS orders
FROM delivered_orders
WHERE is_since_launch
GROUP BY city
ORDER BY net_gmv DESC;
""".strip()
    q_results["Q2"] = con.execute(q_sqls["Q2"]).fetchdf().to_dict(orient="records")

    q_sqls["Q3"] = """
SELECT
    COUNT(*) AS total_orders_since_launch,
    SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) AS night_orders,
    ROUND(100.0 * SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_share_pct
FROM delivered_orders
WHERE is_since_launch;
""".strip()
    q3_row = con.execute(q_sqls["Q3"]).fetchone()
    q_results["Q3"] = {
        "total_orders_since_launch": int(q3_row[0]),
        "night_orders": int(q3_row[1]),
        "night_share_pct": float(q3_row[2]),
    }

    q_sqls["Q4"] = """
SELECT window_type, ROUND(AVG(gmv), 2) AS avg_order_value_gmv
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
""".strip()
    q_results["Q4"] = con.execute(q_sqls["Q4"]).fetchdf().to_dict(orient="records")

    q_sqls["Q5"] = """
SELECT window_type, ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
""".strip()
    q_results["Q5"] = con.execute(q_sqls["Q5"]).fetchdf().to_dict(orient="records")

    q_sqls["Q6"] = f"""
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
    ROUND(CASE WHEN window_type = 'Night' THEN (cm_before_store_cost - {total_night_store_cost}) / orders ELSE cm_before_store_cost / orders END, 2) AS cm_per_order_excl_refunds,
    ROUND(CASE WHEN window_type = 'Night' THEN (cm_incl_refunds_before_store - {total_night_store_cost}) / orders ELSE cm_incl_refunds_before_store / orders END, 2) AS cm_per_order_incl_refunds
FROM base
ORDER BY window_type;
""".strip()
    q_results["Q6"] = con.execute(q_sqls["Q6"]).fetchdf().to_dict(orient="records")

    q_sqls["Q7"] = f"""
WITH city_stores AS (
    SELECT city, COUNT(*) * 56 * {night_store_cost_per_night} AS store_cost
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
""".strip()
    q_results["Q7"] = con.execute(q_sqls["Q7"]).fetchdf().to_dict(orient="records")

    q_sqls["Q8"] = """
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
""".strip()
    q8_row = con.execute(q_sqls["Q8"]).fetchone()
    q_results["Q8"] = {
        "total_night_customers": int(q8_row[0]),
        "repeat_night_customers": int(q8_row[1]),
        "night_repeat_rate_pct": float(q8_row[2]),
    }

    q_sqls["Q9"] = """
SELECT
    window_type,
    ROUND(SUM(refunded_gmv), 2) AS refunded_gmv,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(100.0 * SUM(refunded_gmv) / SUM(gmv), 2) AS refund_rate_pct
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
""".strip()
    q_results["Q9"] = con.execute(q_sqls["Q9"]).fetchdf().to_dict(orient="records")

    q_sqls["Q10"] = "SELECT (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM deduped_orders) AS duplicates_removed;"
    q_results["Q10"] = {"duplicates_removed": int(duplicates_removed)}

    q_sqls["Q11"] = "SELECT COUNT(*) AS utc_raw_rows FROM raw_orders WHERE source_system = 'legacy_pos';"
    q_results["Q11"] = {"utc_raw_rows": int(utc_rows_count)}

    q_sqls["Q12"] = """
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
""".strip()
    q12_df = con.execute(q_sqls["Q12"]).fetchdf()
    ctrl_rate = float(q12_df.loc[q12_df["experiment_group"] == "control", "night_orders_per_user"].iloc[0])
    treat_rate = float(q12_df.loc[q12_df["experiment_group"] == "free_delivery", "night_orders_per_user"].iloc[0])
    lift_pct = round(100.0 * (treat_rate - ctrl_rate) / ctrl_rate, 2) if ctrl_rate > 0 else 0.0
    q_results["Q12"] = {
        "groups": q12_df.to_dict(orient="records"),
        "lift_pct": lift_pct,
    }

    questions_payload = {
        "questions": [
            {"id": f"Q{i}", "sql": q_sqls[f"Q{i}"], "result": q_results[f"Q{i}"]}
            for i in range(1, 13)
        ]
    }
    with open(OUT_DIR / "12_questions.json", "w", encoding="utf-8") as f:
        json.dump(questions_payload, f, indent=2)

    # Write 12_questions.md
    md_lines = ["# Zippto Night Owl — 12 Business Questions\n"]
    for i in range(1, 13):
        qid = f"Q{i}"
        md_lines.append(f"## {qid}\n")
        md_lines.append("```sql\n" + q_sqls[qid] + "\n```\n")
        md_lines.append("**Answer:**\n```json\n" + json.dumps(q_results[qid], indent=2) + "\n```\n")
    with open(OUT_DIR / "12_questions.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    # ---------------------------------------------------------
    # 3. Unit Economics Build-Up (by Hour Band & City)
    # ---------------------------------------------------------
    ue_by_window = con.execute(f"""
        WITH base AS (
            SELECT
                window_type,
                COUNT(*) AS orders,
                ROUND(AVG(gmv), 2) AS avg_gmv,
                ROUND(AVG(discount), 2) AS avg_discount,
                ROUND(AVG(delivery_fee), 2) AS avg_delivery_fee,
                ROUND(AVG(net_revenue), 2) AS avg_net_revenue,
                ROUND(AVG(rider_cost_per_order), 2) AS avg_rider_cost,
                ROUND(AVG(packaging_cost), 2) AS avg_packaging_cost,
                ROUND(AVG(refunded_gmv), 2) AS avg_refund_cost,
                SUM(net_revenue - rider_cost_per_order - packaging_cost) AS total_cm_excl_store,
                SUM(net_revenue - rider_cost_per_order - packaging_cost - refunded_gmv) AS total_cm_incl_ref_excl_store
            FROM delivered_orders
            WHERE is_since_launch
            GROUP BY window_type
        )
        SELECT
            *,
            CASE WHEN window_type = 'Night' THEN ROUND({total_night_store_cost} / orders, 2) ELSE 0.0 END AS avg_night_store_cost,
            CASE WHEN window_type = 'Night' THEN ROUND((total_cm_excl_store - {total_night_store_cost}) / orders, 2) ELSE ROUND(total_cm_excl_store / orders, 2) END AS cm_per_order_excl_refunds,
            CASE WHEN window_type = 'Night' THEN ROUND((total_cm_incl_ref_excl_store - {total_night_store_cost}) / orders, 2) ELSE ROUND(total_cm_incl_ref_excl_store / orders, 2) END AS cm_per_order_incl_refunds
        FROM base
        ORDER BY window_type
    """).fetchdf().to_dict(orient="records")

    ue_by_city_night = con.execute(f"""
        WITH city_stores AS (
            SELECT city, COUNT(*) * 56 * {night_store_cost_per_night} AS store_cost
            FROM stores
            WHERE night_enabled = TRUE
            GROUP BY city
        ),
        city_orders AS (
            SELECT
                city,
                COUNT(*) AS orders,
                ROUND(AVG(gmv), 2) AS avg_gmv,
                ROUND(AVG(net_revenue), 2) AS avg_net_revenue,
                ROUND(AVG(rider_cost_per_order), 2) AS avg_rider_cost,
                ROUND(AVG(packaging_cost), 2) AS avg_packaging_cost,
                ROUND(AVG(refunded_gmv), 2) AS avg_refund_cost,
                SUM(net_revenue - rider_cost_per_order - packaging_cost) AS cm_before_store,
                SUM(net_revenue - rider_cost_per_order - packaging_cost - refunded_gmv) AS cm_incl_ref_before_store
            FROM delivered_orders
            WHERE is_since_launch AND window_type = 'Night'
            GROUP BY city
        )
        SELECT
            o.city,
            o.orders,
            o.avg_gmv,
            o.avg_net_revenue,
            o.avg_rider_cost,
            o.avg_packaging_cost,
            o.avg_refund_cost,
            ROUND(s.store_cost / o.orders, 2) AS avg_night_store_cost,
            ROUND((o.cm_before_store - s.store_cost) / o.orders, 2) AS cm_per_order_excl_refunds,
            ROUND((o.cm_incl_ref_before_store - s.store_cost) / o.orders, 2) AS cm_per_order_incl_refunds,
            ROUND(o.cm_before_store - s.store_cost, 2) AS total_cm_excl_refunds,
            ROUND(o.cm_incl_ref_before_store - s.store_cost, 2) AS total_cm_incl_refunds
        FROM city_orders o
        JOIN city_stores s ON o.city = s.city
        ORDER BY cm_per_order_excl_refunds ASC
    """).fetchdf().to_dict(orient="records")

    ue_by_hour = con.execute("""
        SELECT
            hour_ist,
            window_type,
            COUNT(*) AS orders,
            ROUND(AVG(gmv), 2) AS avg_gmv,
            ROUND(AVG(net_revenue), 2) AS avg_net_revenue,
            ROUND(AVG(rider_cost_per_order), 2) AS avg_rider_cost,
            ROUND(AVG(net_revenue - rider_cost_per_order - packaging_cost), 2) AS cm_before_store_cost
        FROM delivered_orders
        WHERE is_since_launch
        GROUP BY hour_ist, window_type
        ORDER BY hour_ist
    """).fetchdf().to_dict(orient="records")

    unit_economics = {
        "assumptions": {
            "gross_margin_on_goods": gross_margin_rate,
            "packaging_cost_per_order": packaging_cost,
            "night_store_cost_per_store_per_night_inr": night_store_cost_per_night,
            "night_enabled_stores": int(night_enabled_stores),
            "launch_nights": 56,
            "total_night_store_cost_inr": float(total_night_store_cost),
        },
        "by_window": ue_by_window,
        "night_by_city": ue_by_city_night,
        "by_hour": ue_by_hour,
    }
    with open(OUT_DIR / "unit_economics.json", "w", encoding="utf-8") as f:
        json.dump(unit_economics, f, indent=2)

    # ---------------------------------------------------------
    # 4. Experiment Readout (SRM, Pre-launch Balance, ITT, Novelty)
    # ---------------------------------------------------------
    srm_df = con.execute("""
        SELECT experiment_group, COUNT(*) AS users
        FROM experiment_assignment
        GROUP BY experiment_group
        ORDER BY experiment_group
    """).fetchdf()
    ctrl_n = int(srm_df.loc[srm_df["experiment_group"] == "control", "users"].iloc[0])
    treat_n = int(srm_df.loc[srm_df["experiment_group"] == "free_delivery", "users"].iloc[0])
    total_exp_n = ctrl_n + treat_n
    chi2_srm, p_srm = stats.chisquare([ctrl_n, treat_n], f_exp=[total_exp_n / 2, total_exp_n / 2])

    pre_balance_df = con.execute("""
        SELECT
            e.experiment_group,
            COUNT(d.order_id) AS pre_orders,
            ROUND(COUNT(d.order_id) * 1.0 / COUNT(DISTINCT e.customer_id), 4) AS pre_orders_per_user,
            ROUND(AVG(d.gmv), 2) AS pre_aov
        FROM experiment_assignment e
        LEFT JOIN delivered_orders d
            ON e.customer_id = d.customer_id
           AND NOT d.is_since_launch
        GROUP BY e.experiment_group
        ORDER BY e.experiment_group
    """).fetchdf().to_dict(orient="records")

    # ITT user-level table
    itt_df = con.execute("""
        SELECT
            e.customer_id,
            e.experiment_group,
            COUNT(d.order_id) AS night_orders,
            CASE WHEN COUNT(d.order_id) > 0 THEN 1 ELSE 0 END AS converted,
            COALESCE(SUM(d.gmv), 0.0) AS night_gmv,
            COALESCE(SUM(d.net_revenue - d.rider_cost_per_order - d.packaging_cost), 0.0) AS night_cm_before_store
        FROM experiment_assignment e
        LEFT JOIN delivered_orders d
            ON e.customer_id = d.customer_id
           AND d.is_since_launch
           AND d.window_type = 'Night'
        GROUP BY e.customer_id, e.experiment_group
    """).fetchdf()

    ctrl_df = itt_df[itt_df["experiment_group"] == "control"]
    treat_df = itt_df[itt_df["experiment_group"] == "free_delivery"]

    # Conversion rate
    c_conv = int(ctrl_df["converted"].sum())
    t_conv = int(treat_df["converted"].sum())
    c_conv_rate = c_conv / len(ctrl_df)
    t_conv_rate = t_conv / len(treat_df)
    _, p_conv = stats.ttest_ind(treat_df["converted"], ctrl_df["converted"], equal_var=False)

    # Order frequency
    c_freq_m, c_freq_lo, c_freq_hi = mean_ci(ctrl_df["night_orders"].to_numpy())
    t_freq_m, t_freq_lo, t_freq_hi = mean_ci(treat_df["night_orders"].to_numpy())
    _, p_freq = stats.ttest_ind(treat_df["night_orders"], ctrl_df["night_orders"], equal_var=False)

    # CM per user (before store cost)
    c_cm_m, c_cm_lo, c_cm_hi = mean_ci(ctrl_df["night_cm_before_store"].to_numpy())
    t_cm_m, t_cm_lo, t_cm_hi = mean_ci(treat_df["night_cm_before_store"].to_numpy())
    _, p_cm = stats.ttest_ind(treat_df["night_cm_before_store"], ctrl_df["night_cm_before_store"], equal_var=False)

    # AOV among night orders
    aov_df = con.execute("""
        SELECT e.experiment_group, d.gmv
        FROM delivered_orders d
        JOIN experiment_assignment e ON d.customer_id = e.customer_id
        WHERE d.is_since_launch AND d.window_type = 'Night'
    """).fetchdf()
    c_aov_arr = aov_df[aov_df["experiment_group"] == "control"]["gmv"].to_numpy()
    t_aov_arr = aov_df[aov_df["experiment_group"] == "free_delivery"]["gmv"].to_numpy()
    c_aov_m, c_aov_lo, c_aov_hi = mean_ci(c_aov_arr)
    t_aov_m, t_aov_lo, t_aov_hi = mean_ci(t_aov_arr)
    _, p_aov = stats.ttest_ind(t_aov_arr, c_aov_arr, equal_var=False)

    # Weekly novelty effect
    novelty_df = con.execute("""
        WITH weeks AS (SELECT DISTINCT launch_week FROM delivered_orders WHERE is_since_launch ORDER BY launch_week),
        users AS (SELECT experiment_group, COUNT(*) AS n_users FROM experiment_assignment GROUP BY experiment_group),
        orders_wk AS (
            SELECT
                d.launch_week,
                e.experiment_group,
                COUNT(*) AS night_orders
            FROM delivered_orders d
            JOIN experiment_assignment e ON d.customer_id = e.customer_id
            WHERE d.is_since_launch AND d.window_type = 'Night'
            GROUP BY d.launch_week, e.experiment_group
        )
        SELECT
            w.launch_week,
            u.experiment_group,
            COALESCE(o.night_orders, 0) AS night_orders,
            ROUND(COALESCE(o.night_orders, 0) * 1.0 / u.n_users, 4) AS orders_per_user
        FROM weeks w
        CROSS JOIN users u
        LEFT JOIN orders_wk o ON w.launch_week = o.launch_week AND u.experiment_group = o.experiment_group
        ORDER BY w.launch_week, u.experiment_group
    """).fetchdf()

    novelty_series = []
    for wk in sorted(novelty_df["launch_week"].unique()):
        sub = novelty_df[novelty_df["launch_week"] == wk]
        c_r = float(sub[sub["experiment_group"] == "control"]["orders_per_user"].iloc[0])
        t_r = float(sub[sub["experiment_group"] == "free_delivery"]["orders_per_user"].iloc[0])
        lift = round(100.0 * (t_r - c_r) / c_r, 2) if c_r > 0 else 0.0
        novelty_series.append({
            "launch_week": int(wk),
            "control_orders_per_user": c_r,
            "free_delivery_orders_per_user": t_r,
            "lift_pct": lift,
        })

    experiment_readout = {
        "srm": {
            "control_users": ctrl_n,
            "free_delivery_users": treat_n,
            "chi2_stat": round(float(chi2_srm), 4),
            "p_value": round(float(p_srm), 4),
            "passed": bool(p_srm >= 0.01),
        },
        "pre_launch_balance": pre_balance_df,
        "itt_metrics": {
            "conversion_rate": {
                "control": round(c_conv_rate * 100, 3),
                "control_ci": [round(x * 100, 3) for x in wilson_ci(c_conv, len(ctrl_df))],
                "free_delivery": round(t_conv_rate * 100, 3),
                "free_delivery_ci": [round(x * 100, 3) for x in wilson_ci(t_conv, len(treat_df))],
                "lift_pct": round(100.0 * (t_conv_rate - c_conv_rate) / c_conv_rate, 2),
                "p_value": float(p_conv),
            },
            "order_frequency": {
                "control": round(c_freq_m, 4),
                "control_ci": [round(c_freq_lo, 4), round(c_freq_hi, 4)],
                "free_delivery": round(t_freq_m, 4),
                "free_delivery_ci": [round(t_freq_lo, 4), round(t_freq_hi, 4)],
                "lift_pct": round(100.0 * (t_freq_m - c_freq_m) / c_freq_m, 2),
                "p_value": float(p_freq),
            },
            "aov_gmv": {
                "control": round(c_aov_m, 2),
                "control_ci": [round(c_aov_lo, 2), round(c_aov_hi, 2)],
                "free_delivery": round(t_aov_m, 2),
                "free_delivery_ci": [round(t_aov_lo, 2), round(t_aov_hi, 2)],
                "lift_pct": round(100.0 * (t_aov_m - c_aov_m) / c_aov_m, 2),
                "p_value": float(p_aov),
            },
            "cm_per_user_before_store_cost": {
                "control": round(c_cm_m, 2),
                "control_ci": [round(c_cm_lo, 2), round(c_cm_hi, 2)],
                "free_delivery": round(t_cm_m, 2),
                "free_delivery_ci": [round(t_cm_lo, 2), round(t_cm_hi, 2)],
                "p_value": float(p_cm),
            },
        },
        "novelty_weekly": novelty_series,
    }
    with open(OUT_DIR / "experiment_readout.json", "w", encoding="utf-8") as f:
        json.dump(experiment_readout, f, indent=2)

    # ---------------------------------------------------------
    # 5. Bonus Analyses (Halo Effect & 4-Week Demand Forecast)
    # ---------------------------------------------------------
    halo_df = con.execute("""
        WITH night_users AS (
            SELECT DISTINCT customer_id
            FROM delivered_orders
            WHERE is_since_launch AND window_type = 'Night'
        ),
        user_day_orders AS (
            SELECT
                c.customer_id,
                CASE WHEN n.customer_id IS NOT NULL THEN 'Night Adopter' ELSE 'Day-Only User' END AS cohort,
                SUM(CASE WHEN NOT d.is_since_launch AND d.window_type = 'Day' THEN 1 ELSE 0 END) AS pre_day_orders,
                SUM(CASE WHEN d.is_since_launch AND d.window_type = 'Day' THEN 1 ELSE 0 END) AS post_day_orders
            FROM customers c
            LEFT JOIN night_users n ON c.customer_id = n.customer_id
            LEFT JOIN delivered_orders d ON c.customer_id = d.customer_id
            GROUP BY c.customer_id, cohort
        )
        SELECT
            cohort,
            COUNT(*) AS users,
            ROUND(AVG(pre_day_orders), 3) AS avg_pre_day_orders,
            ROUND(AVG(post_day_orders), 3) AS avg_post_day_orders,
            ROUND(AVG(post_day_orders - pre_day_orders), 3) AS delta_day_orders
        FROM user_day_orders
        GROUP BY cohort
        ORDER BY cohort
    """).fetchdf().to_dict(orient="records")

    weekly_city_night = con.execute("""
        SELECT
            launch_week,
            city,
            COUNT(*) AS night_orders
        FROM delivered_orders
        WHERE is_since_launch AND window_type = 'Night'
        GROUP BY launch_week, city
        ORDER BY city, launch_week
    """).fetchdf()

    forecast_rows = []
    for city, grp in weekly_city_night.groupby("city"):
        x = grp["launch_week"].to_numpy(dtype=float)
        y = grp["night_orders"].to_numpy(dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        for fw in [9, 10, 11, 12]:
            pred = max(0, round(float(slope * fw + intercept)))
            forecast_rows.append({"city": city, "launch_week": fw, "predicted_night_orders": pred, "type": "forecast"})

    bonus_analyses = {
        "halo_effect": {
            "cohorts": halo_df,
            "caveat": "Observational comparison: Night Adopters self-select into night ordering and may already be higher-frequency power users (selection bias)."
        },
        "four_week_night_forecast": forecast_rows,
    }
    with open(OUT_DIR / "bonus_analyses.json", "w", encoding="utf-8") as f:
        json.dump(bonus_analyses, f, indent=2)

    # ---------------------------------------------------------
    # 6. Dashboard-Ready Aggregated JSONs (for Power BI cross-filtering)
    # ---------------------------------------------------------
    weekly_trends = con.execute("""
        SELECT
            CAST(order_week_ist AS VARCHAR) AS week_start,
            launch_week,
            is_since_launch,
            city,
            window_type,
            COUNT(*) AS orders,
            ROUND(SUM(gmv), 2) AS gmv,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(SUM(refunded_gmv), 2) AS refunded_gmv,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(rider_cost_per_order), 2) AS rider_cost,
            ROUND(SUM(packaging_cost), 2) AS packaging_cost,
            SUM(CASE WHEN is_on_time THEN 1 ELSE 0 END) AS on_time_orders
        FROM delivered_orders
        GROUP BY 1, 2, 3, 4, 5
        ORDER BY 1, 4, 5
    """).fetchdf().to_dict(orient="records")

    store_breakdown = con.execute("""
        SELECT
            d.store_id,
            d.city,
            s.night_enabled,
            d.window_type,
            COUNT(*) AS orders,
            ROUND(SUM(d.net_gmv), 2) AS net_gmv,
            ROUND(AVG(d.gmv), 2) AS avg_gmv,
            ROUND(100.0 * AVG(CASE WHEN d.is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct,
            ROUND(SUM(d.net_revenue - d.rider_cost_per_order - d.packaging_cost), 2) AS cm_before_store
        FROM delivered_orders d
        JOIN stores s ON d.store_id = s.store_id
        WHERE d.is_since_launch
        GROUP BY 1, 2, 3, 4
        ORDER BY d.city, d.store_id, d.window_type
    """).fetchdf().to_dict(orient="records")

    # Save weekly_trends.json and store_breakdown.json to outputs/
    with open(OUT_DIR / "weekly_trends.json", "w", encoding="utf-8") as f:
        json.dump(weekly_trends, f, indent=2)
    with open(OUT_DIR / "store_breakdown.json", "w", encoding="utf-8") as f:
        json.dump(store_breakdown, f, indent=2)

    print("Pipeline completed successfully!")
    print(f"Raw rows: {raw_count:,} | Delivered orders: {delivered_count:,}")


if __name__ == "__main__":
    run_pipeline()
