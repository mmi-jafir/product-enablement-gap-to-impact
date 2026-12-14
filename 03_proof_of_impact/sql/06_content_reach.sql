-- 06_content_reach.sql: M9 readers of the new articles, and how often the bot cites them.

-- result: m9_content_reach
WITH readers AS (
    SELECT content_id, count(DISTINCT person_id) AS readers
    FROM learning WHERE event_type = 'article_view' AND content_id IN ('C026', 'C027')
    GROUP BY content_id
),
bot_chats AS (
    SELECT CASE t.theme_id WHEN 'TH04' THEN 'C026' ELSE 'C027' END AS content_id,
           count(DISTINCT t.ticket_id) AS bot_chats,
           count(DISTINCT m.ticket_id) FILTER (WHERE m.content_id_cited IN ('C026', 'C027')) AS chats_citing_new_article
    FROM t JOIN messages m ON m.ticket_id = t.ticket_id AND m.sender_type = 'bot'
    WHERE t.year = 2026 AND t.theme_id IN ('TH03', 'TH04')
    GROUP BY 1
)
SELECT content_id, readers, bot_chats, chats_citing_new_article,
       round(chats_citing_new_article / bot_chats, 4) AS share_citing
FROM readers JOIN bot_chats USING (content_id)
ORDER BY content_id;
