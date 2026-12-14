-- 01_volumes.sql: M1 tickets per theme, and client activity (context).

-- result: m1_tickets_per_theme
SELECT theme_id, theme_group,
       count(*) FILTER (WHERE year = 2025) AS tickets_q2_2025,
       count(*) FILTER (WHERE year = 2026) AS tickets_q2_2026
FROM t
GROUP BY theme_id, theme_group
ORDER BY theme_group DESC, theme_id;

-- result: context_client_activity
SELECT sum(times_used) FILTER (WHERE month < DATE '2026-01-01') AS purchase_requests_q2_2025,
       sum(times_used) FILTER (WHERE month >= DATE '2026-01-01') AS purchase_requests_q2_2026,
       round(purchase_requests_q2_2026 / purchase_requests_q2_2025 - 1, 4) AS change
FROM usage
WHERE feature = 'purchase_requests';
