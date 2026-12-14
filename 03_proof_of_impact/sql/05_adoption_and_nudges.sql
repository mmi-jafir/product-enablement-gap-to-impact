-- 05_adoption_and_nudges.sql: M7 substitute adoption, M8 nudge effect (randomised pilot).
-- Approvers = the same people in both years: role approver, created before 1 April 2025.

-- result: m7_m8_adoption
WITH approvers AS (
    SELECT u.user_id, p.nudge_group
    FROM users u JOIN nudge_pilot p USING (client_id)
    WHERE u.role = 'approver' AND u.created_at < DATE '2025-04-01'
),
used AS (
    SELECT DISTINCT user_id, year(month) AS year FROM usage WHERE feature = 'substitute'
),
rates AS (
    SELECT y.year, a.nudge_group, count(*) AS approvers,
           count(u.user_id) AS set_a_substitute,
           count(u.user_id)::DOUBLE / count(*) AS adoption
    FROM approvers a CROSS JOIN (VALUES (2025), (2026)) y(year)
    LEFT JOIN used u ON u.user_id = a.user_id AND u.year = y.year
    GROUP BY y.year, a.nudge_group
)
SELECT CAST(year AS VARCHAR) || ' group ' || nudge_group AS what, approvers, set_a_substitute,
       round(adoption, 4) AS adoption, NULL::DOUBLE AS ci_low, NULL::DOUBLE AS ci_high
FROM rates
UNION ALL
-- Fair: A minus B in 2026, with a 95% range (normal approximation)
SELECT 'nudge effect 2026 (A - B, randomised)', NULL, NULL,
       round(a.adoption - b.adoption, 4),
       round(a.adoption - b.adoption - 1.96 * sqrt(a.adoption * (1 - a.adoption) / a.approvers + b.adoption * (1 - b.adoption) / b.approvers), 4),
       round(a.adoption - b.adoption + 1.96 * sqrt(a.adoption * (1 - a.adoption) / a.approvers + b.adoption * (1 - b.adoption) / b.approvers), 4)
FROM rates a, rates b WHERE a.year = 2026 AND a.nudge_group = 'A' AND b.year = 2026 AND b.nudge_group = 'B'
UNION ALL
-- Naive: group A in 2026 vs group A in 2025 (mixes the nudge with the article and the trend)
SELECT 'naive "effect" (A 2026 - A 2025)', NULL, NULL, round(a.adoption - b.adoption, 4), NULL, NULL
FROM rates a, rates b WHERE a.year = 2026 AND a.nudge_group = 'A' AND b.year = 2025 AND b.nudge_group = 'A'
ORDER BY what;
