CREATE SCHEMA IF NOT EXISTS analytics;

CREATE OR REPLACE VIEW analytics.fact_orders AS
SELECT o.order_id, o.customer_id, o.status, o.purchased_at,
       COALESCE(p.revenue, 0)::numeric(16,2) AS revenue,
       r.review_score
FROM crm.orders o
LEFT JOIN (
  SELECT order_id, SUM(payment_value) AS revenue FROM crm.payments GROUP BY order_id
) p USING (order_id)
LEFT JOIN (
  SELECT order_id, AVG(score)::numeric(4,2) AS review_score FROM crm.reviews GROUP BY order_id
) r USING (order_id);

CREATE MATERIALIZED VIEW IF NOT EXISTS analytics.customer_360 AS
SELECT c.customer_id, c.customer_unique_id, c.city, c.state, c.origin,
       COUNT(f.order_id)::bigint AS order_count,
       COALESCE(SUM(f.revenue), 0)::numeric(18,2) AS lifetime_value,
       MAX(f.purchased_at) AS last_order_at,
       AVG(f.review_score)::numeric(4,2) AS average_review_score,
       EXTRACT(day FROM now() - MAX(f.purchased_at))::integer AS recency_days
FROM crm.customers c
LEFT JOIN analytics.fact_orders f USING (customer_id)
GROUP BY c.customer_id, c.customer_unique_id, c.city, c.state, c.origin;

CREATE UNIQUE INDEX IF NOT EXISTS ux_customer_360_customer ON analytics.customer_360(customer_id);

CREATE OR REPLACE PROCEDURE analytics.refresh_customer_360()
LANGUAGE SQL AS $$ REFRESH MATERIALIZED VIEW analytics.customer_360 $$;

CREATE OR REPLACE VIEW analytics.crm_cube AS
SELECT date_trunc('month', purchased_at)::date AS month,
       status::text AS order_status,
       c.state,
       COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT f.customer_id) AS customers,
       SUM(revenue)::numeric(18,2) AS revenue,
       AVG(review_score)::numeric(4,2) AS average_review_score
FROM analytics.fact_orders f
JOIN crm.customers c USING (customer_id)
GROUP BY CUBE (date_trunc('month', purchased_at)::date, status::text, c.state);

COMMENT ON MATERIALIZED VIEW analytics.customer_360 IS
'Decision-ready customer profile. Refresh with CALL analytics.refresh_customer_360().';
