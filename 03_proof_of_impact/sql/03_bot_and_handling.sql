-- 03_bot_and_handling.sql: M3 bot resolution, M4 "bot couldn't answer", M5 unnecessary escalations.
-- Bot resolution = bot-only tickets / chat tickets (emails never reach the bot).

-- result: m3_m5_bot_and_handling
WITH rows AS (
    SELECT CASE WHEN theme_group = 'fixed' THEN theme_id ELSE 'control (all)' END AS theme, year,
           count(*) FILTER (WHERE channel = 'in_app_chat')       AS chats,
           count(*) FILTER (WHERE handled_by = 'bot_only')       AS bot_only,
           count(*) FILTER (WHERE handling = 'bot_couldnt_answer')   AS bot_couldnt_answer,
           count(*) FILTER (WHERE handling = 'unnecessary_escalation') AS unnecessary_escalations
    FROM t WHERE theme_group IN ('fixed', 'control')
    GROUP BY 1, 2
)
SELECT theme,
       max(chats) FILTER (WHERE year = 2025) AS chats_2025,
       max(chats) FILTER (WHERE year = 2026) AS chats_2026,
       round(max(bot_only::DOUBLE / chats) FILTER (WHERE year = 2025), 4) AS bot_resolution_2025,
       round(max(bot_only::DOUBLE / chats) FILTER (WHERE year = 2026), 4) AS bot_resolution_2026,
       max(bot_couldnt_answer) FILTER (WHERE year = 2025)      AS bot_couldnt_answer_2025,
       max(bot_couldnt_answer) FILTER (WHERE year = 2026)      AS bot_couldnt_answer_2026,
       max(unnecessary_escalations) FILTER (WHERE year = 2025) AS unnecessary_escalations_2025,
       max(unnecessary_escalations) FILTER (WHERE year = 2026) AS unnecessary_escalations_2026
FROM rows GROUP BY theme ORDER BY theme DESC;
