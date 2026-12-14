-- 02_fair_change.sql: M2 naive vs fair change in tickets on the fixed themes.
-- Fair change = (fixed theme 2026 / 2025) / (control themes 2026 / 2025) - 1

-- result: m2_fair_change
WITH counts AS (
    SELECT theme_id, theme_group,
           count(*) FILTER (WHERE year = 2025) AS n_2025,
           count(*) FILTER (WHERE year = 2026) AS n_2026
    FROM t GROUP BY theme_id, theme_group
),
control AS (
    SELECT sum(n_2026) / sum(n_2025) AS ratio FROM counts WHERE theme_group = 'control'
),
targets AS (  -- proposed targets from the enablement briefs
    SELECT * FROM (VALUES ('TH04', -0.40), ('TH03', -0.25)) AS x(theme_id, target)
)
SELECT c.theme_id, c.n_2025, c.n_2026,
       round(c.n_2026 / c.n_2025 - 1, 4)                 AS naive_change,
       round(control.ratio - 1, 4)                       AS control_change,
       round((c.n_2026 / c.n_2025) / control.ratio - 1, 4) AS fair_change,
       tg.target,
       CASE WHEN (c.n_2026 / c.n_2025) / control.ratio - 1 <= tg.target THEN 'met'
            WHEN (c.n_2026 / c.n_2025) / control.ratio - 1 < 0 THEN 'partly met'
            ELSE 'not met' END                           AS result
FROM counts c CROSS JOIN control JOIN targets tg USING (theme_id)
ORDER BY c.theme_id DESC;
