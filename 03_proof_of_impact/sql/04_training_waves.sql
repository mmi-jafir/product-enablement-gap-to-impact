-- 04_training_waves.sql: M6 wrong-answer rate on theme 3, trained vs not yet trained agents.
-- Fair window: 1 April - 24 May 2026 (wave 1 trained in March, wave 2 from 25 May).
-- Reported by group only, never by agent.

-- result: m6_training_waves
WITH trained AS (
    SELECT person_id AS agent_id, min(event_date) AS trained_on
    FROM learning WHERE event_type = 'training_completed' AND content_id = 'C029'
    GROUP BY 1
),
tickets_th03 AS (
    SELECT t.*, CASE WHEN tr.trained_on IS NOT NULL AND t.created_at >= tr.trained_on THEN 'trained' ELSE 'not yet trained' END AS status
    FROM t LEFT JOIN trained tr ON t.assigned_agent_id = tr.agent_id
    WHERE t.theme_id = 'TH03' AND t.handled_by <> 'bot_only'
)
SELECT 'fair: 1 Apr - 24 May 2026' AS comparison, status,
       count(*) AS agent_tickets,
       count(*) FILTER (WHERE handling = 'wrong_answer_agent') AS wrong_answers,
       round(count(*) FILTER (WHERE handling = 'wrong_answer_agent') / count(*), 4) AS wrong_answer_rate,
       count(*) FILTER (WHERE handling = 'unnecessary_escalation') AS unnecessary_escalations,
       CASE WHEN count(*) < 10 THEN 'too few to judge' ELSE '' END AS note
FROM tickets_th03
WHERE year = 2026 AND created_at < TIMESTAMP '2026-05-25'
GROUP BY status
UNION ALL
SELECT 'naive: all agents, Q2 2025 vs Q2 2026', CAST(year AS VARCHAR),
       count(*), count(*) FILTER (WHERE handling = 'wrong_answer_agent'),
       round(count(*) FILTER (WHERE handling = 'wrong_answer_agent') / count(*), 4),
       count(*) FILTER (WHERE handling = 'unnecessary_escalation'),
       'mixes training with everything else that changed'
FROM tickets_th03 GROUP BY year
ORDER BY comparison, status;
