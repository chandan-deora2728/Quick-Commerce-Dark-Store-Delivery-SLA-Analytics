-- 1. Dark-Store SLA Compliance & Revenue Ranking (CTE + DENSE_RANK)
WITH store_kpis AS (
    SELECT
        d.store_id,
        d.store_name,
        d.city,
        COUNT(o.order_id) AS total_orders,
        ROUND(AVG(o.total_delivery_mins), 2) AS avg_delivery_mins,
        ROUND(100.0 * SUM(CASE WHEN o.sla_breached = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_compliance_pct,
        ROUND(SUM(CASE WHEN o.order_status = 'Delivered' THEN o.order_value_inr ELSE 0 END), 2) AS delivered_gmv_inr,
        ROUND(SUM(CASE WHEN o.order_status = 'Cancelled' THEN o.order_value_inr ELSE 0 END), 2) AS lost_gmv_inr
    FROM orders o
    JOIN dark_stores d ON o.store_id = d.store_id
    GROUP BY d.store_id, d.store_name, d.city
)
SELECT
    *,
    DENSE_RANK() OVER (ORDER BY sla_compliance_pct DESC) AS sla_rank
FROM store_kpis
ORDER BY sla_rank;

-- 2. Hourly Demand & SLA Breach Pattern
SELECT
    order_hour,
    is_peak_hour,
    COUNT(*) AS total_orders,
    ROUND(AVG(total_delivery_mins), 2) AS avg_delivery_mins,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) AS sla_breach_pct
FROM orders
GROUP BY order_hour, is_peak_hour
ORDER BY order_hour;

-- 3. Revenue Leakage by Cancellation Reason
SELECT
    cancel_reason,
    COUNT(*) AS cancelled_orders,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders WHERE order_status = 'Cancelled'), 2) AS share_pct,
    ROUND(SUM(order_value_inr), 2) AS lost_revenue_inr
FROM orders
WHERE order_status = 'Cancelled'
GROUP BY cancel_reason
ORDER BY lost_revenue_inr DESC;
