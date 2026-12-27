# Zippto Night Owl — 12 Business Questions

## Q1

```sql
SELECT COUNT(*) AS total_delivered_orders FROM delivered_orders;
```

**Answer:**
```json
{
  "total_delivered_orders": 316981
}
```

## Q2

```sql
SELECT city, ROUND(SUM(net_gmv), 2) AS net_gmv, COUNT(*) AS orders
FROM delivered_orders
WHERE is_since_launch
GROUP BY city
ORDER BY net_gmv DESC;
```

**Answer:**
```json
[
  {
    "city": "Bengaluru",
    "net_gmv": 32123771.74,
    "orders": 58749
  },
  {
    "city": "Mumbai",
    "net_gmv": 29164027.49,
    "orders": 53326
  },
  {
    "city": "Gurugram",
    "net_gmv": 17017372.66,
    "orders": 31009
  },
  {
    "city": "Hyderabad",
    "net_gmv": 16815852.52,
    "orders": 30642
  }
]
```

## Q3

```sql
SELECT
    COUNT(*) AS total_orders_since_launch,
    SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) AS night_orders,
    ROUND(100.0 * SUM(CASE WHEN window_type = 'Night' THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_share_pct
FROM delivered_orders
WHERE is_since_launch;
```

**Answer:**
```json
{
  "total_orders_since_launch": 173726,
  "night_orders": 29343,
  "night_share_pct": 16.89
}
```

## Q4

```sql
SELECT window_type, ROUND(AVG(gmv), 2) AS avg_order_value_gmv
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
```

**Answer:**
```json
[
  {
    "window_type": "Day",
    "avg_order_value_gmv": 575.3
  },
  {
    "window_type": "Night",
    "avg_order_value_gmv": 475.08
  }
]
```

## Q5

```sql
SELECT window_type, ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
FROM delivered_orders
WHERE is_since_launch
GROUP BY window_type
ORDER BY window_type;
```

**Answer:**
```json
[
  {
    "window_type": "Day",
    "on_time_pct": 66.58
  },
  {
    "window_type": "Night",
    "on_time_pct": 80.31
  }
]
```

## Q6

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

**Answer:**
```json
[
  {
    "window_type": "Day",
    "orders": 144383,
    "cm_per_order_excl_refunds": 97.17,
    "cm_per_order_incl_refunds": 86.76
  },
  {
    "window_type": "Night",
    "orders": 29343,
    "cm_per_order_excl_refunds": -21.52,
    "cm_per_order_incl_refunds": -34.44
  }
]
```

## Q7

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

**Answer:**
```json
[
  {
    "city": "Hyderabad",
    "night_orders": 5061,
    "cm_per_night_order": -52.14
  },
  {
    "city": "Gurugram",
    "night_orders": 5239,
    "cm_per_night_order": -50.65
  },
  {
    "city": "Mumbai",
    "night_orders": 8973,
    "cm_per_night_order": -9.41
  },
  {
    "city": "Bengaluru",
    "night_orders": 10070,
    "cm_per_night_order": -1.77
  }
]
```

## Q8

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

**Answer:**
```json
{
  "total_night_customers": 8968,
  "repeat_night_customers": 7687,
  "night_repeat_rate_pct": 85.72
}
```

## Q9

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

**Answer:**
```json
[
  {
    "window_type": "Day",
    "refunded_gmv": 1503782.75,
    "total_gmv": 83063651.18,
    "refund_rate_pct": 1.81
  },
  {
    "window_type": "Night",
    "refunded_gmv": 378998.28,
    "total_gmv": 13940154.26,
    "refund_rate_pct": 2.72
  }
]
```

## Q10

```sql
SELECT (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM deduped_orders) AS duplicates_removed;
```

**Answer:**
```json
{
  "duplicates_removed": 3702
}
```

## Q11

```sql
SELECT COUNT(*) AS utc_raw_rows FROM raw_orders WHERE source_system = 'legacy_pos';
```

**Answer:**
```json
{
  "utc_raw_rows": 102224
}
```

## Q12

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

**Answer:**
```json
{
  "groups": [
    {
      "experiment_group": "control",
      "assigned_users": 20902,
      "total_night_orders": 13589.0,
      "night_orders_per_user": 0.6501
    },
    {
      "experiment_group": "free_delivery",
      "assigned_users": 21098,
      "total_night_orders": 15754.0,
      "night_orders_per_user": 0.7467
    }
  ],
  "lift_pct": 14.86
}
```
