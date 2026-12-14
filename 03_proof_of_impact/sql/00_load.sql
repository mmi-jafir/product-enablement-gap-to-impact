-- 00_load.sql: makes the data files available as tables, and builds one
-- joined view "t" that every metric uses. Run from the repo root.

CREATE OR REPLACE VIEW tickets     AS SELECT * FROM read_csv('03_proof_of_impact/data/tickets.csv', header = true);
CREATE OR REPLACE VIEW answer_key  AS SELECT * FROM read_csv('03_proof_of_impact/data/answer_key.csv', header = true);
CREATE OR REPLACE VIEW messages    AS SELECT * FROM read_csv('03_proof_of_impact/data/messages_2026.csv', header = true);
CREATE OR REPLACE VIEW usage       AS SELECT * FROM read_csv('03_proof_of_impact/data/monthly_usage.csv', header = true);
CREATE OR REPLACE VIEW learning    AS SELECT * FROM read_csv('03_proof_of_impact/data/learning_events.csv', header = true);
CREATE OR REPLACE VIEW nudge_pilot AS SELECT * FROM read_csv('03_proof_of_impact/data/nudge_pilot.csv', header = true);
CREATE OR REPLACE VIEW users       AS SELECT * FROM read_csv('spendstone_world/master_data/users.csv', header = true);

-- Theme groups (see docs/metric_definitions.md, ground rules)
CREATE OR REPLACE VIEW theme_groups AS
SELECT * FROM (VALUES
    ('TH03', 'fixed'), ('TH04', 'fixed'),
    ('TH02', 'control'), ('TH06', 'control'), ('TH07', 'control'), ('TH09', 'control'), ('TH10', 'control'),
    ('TH11', 'control'), ('TH12', 'control'), ('TH13', 'control'), ('TH14', 'control'), ('TH15', 'control'),
    ('TH01', 'excluded'), ('TH05', 'excluded'), ('TH08', 'excluded')
) AS g(theme_id, theme_group);

-- One row per ticket in the two quarters we compare, with its true labels
CREATE OR REPLACE VIEW t AS
SELECT tk.*, ak.theme_id, ak.cause, ak.handling, g.theme_group,
       CASE WHEN tk.created_at < TIMESTAMP '2026-01-01' THEN 2025 ELSE 2026 END AS year
FROM tickets tk
JOIN answer_key ak USING (ticket_id)
JOIN theme_groups g USING (theme_id)
WHERE (tk.created_at >= TIMESTAMP '2025-04-01' AND tk.created_at < TIMESTAMP '2025-07-01')
   OR (tk.created_at >= TIMESTAMP '2026-04-01' AND tk.created_at < TIMESTAMP '2026-07-01');
