# Shared data model

*All Spendstone data lives in these tables. Every module and the Power BI report use the same ones.*

**Time period:** Diagnose = January–December 2025 · Fixes built = January–March 2026 · Impact measured = April–June 2026 (compared with April–June 2025).

## How the tables connect

```mermaid
erDiagram
    CLIENTS ||--o{ USERS : has
    CLIENTS ||--o{ TICKETS : raises
    USERS ||--o{ TICKETS : opens
    TICKETS ||--|{ MESSAGES : contains
    STAFF ||--o{ MESSAGES : writes
    STAFF ||--o{ CLIENTS : onboards
    THEMES ||--o{ CONTENT : "is covered by"
    CONTENT ||--o{ MESSAGES : "is cited in"
    TICKETS ||--|| ANSWER_KEY : "has hidden truth"
    TICKETS ||--o{ AI_LABELS : "is labelled by AI"
    TICKETS ||--o| MANUAL_LABELS : "is labelled by you"
    USERS ||--o{ MONTHLY_USAGE : generates
    USERS ||--o{ LEARNING_EVENTS : completes
    STAFF ||--o{ LEARNING_EVENTS : completes
    CONTENT ||--o{ LEARNING_EVENTS : "is used in"
```

A **dates** table (one row per day) connects to every table with a date. Power BI needs it for time-based charts.

## The 13 tables at a glance

| Group | Table | One row is… | About how many rows | Filled in |
|---|---|---|---|---|
| **Master data** | clients | a client company | 120 | Design week |
| | users | a person at a client, or a supplier | 3,000 | Design week |
| | staff | a support agent or implementation consultant | 18 | Design week |
| | themes | one of the 15 themes | 15 | Design week |
| | content | a help article, quiz or training module | 25 at start, more after Module 2 | Design week + Module 2 |
| | dates | a calendar day | 550 | Design week |
| **Activity** | tickets | a support conversation | 1,000 (2025) + 250 (Apr–Jun 2026) | Module 1 + Module 3 |
| | messages | one message in a ticket | about 6,000 | Module 1 + Module 3 |
| | monthly_usage | one user's use of one feature in one month | about 100,000 | Module 1 + Module 3 |
| | learning_events | someone reading an article or completing a quiz or training | a few thousand | Module 3 |
| **Labels** | answer_key | the hidden true labels of a ticket (**never shown to the AI**) | 1,250 | Module 1 + Module 3 |
| | ai_labels | the AI's labels for a ticket, per run (v1, v2) | 2,500 | Module 1 |
| | manual_labels | your hand labels | 150 | Module 1 |

## Master data columns (v2.3)

All master data is in `spendstone_world/master_data/`, built by `01_make_master_data.py`.

| Table | Columns |
|---|---|
| clients | client_id, client_name (invented), industry, country, employees, default_language, accounting_system, contract_value_eur, contract_start, go_live_date, onboarded_by |
| users | user_id, client_id, user_type (client_staff or supplier), role, language, created_at |
| staff | staff_id, job (support_agent or implementation_consultant), team, start_date, speaks_german |
| themes | theme_id, theme_name, module, who_asks, main_cause, sometimes_also, timing, active_from, tickets_2025, content_id |
| content | content_id, content_type, title_en, title_de, module, theme_id, published_date, status, scope_note, path_en, path_de |
| dates | date, year, quarter, month, month_name, iso_week, weekday, is_weekend, is_de_public_holiday, is_month_end_window, is_holiday_season, period |

## Label tables (v2.3)

| Table | Columns |
|---|---|
| answer_key | ticket_id, theme_id, cause, best_guess_if_unclear, handling, is_tricky, tricky_type, tag_status (correct, wrong, missing), has_fake_pii, pii_type, planted_findings |
| pii_truth | ticket_id, message_sequence, pii_type, value (every fake personal detail inserted, for scoring the redaction step) |
| ai_labels | run_id, ticket_id, model, prompt_version, theme_id, cause, best_guess_if_unclear, confidence, handling, reason, evidence, labelled_at |
| manual_labels | ticket_id, theme_id, cause, best_guess_if_unclear, handling, labelled_at, note |

## The two most important tables

**tickets**, the visible ticket data, like a Zendesk export:

| Field | Example | Notes |
|---|---|---|
| ticket_id | T00042 | |
| client_id, user_id | CL017, U01234 | Who raised it |
| created_at, solved_at | 2025-03-14 09:12 | |
| channel | in_app_chat | in_app_chat or email |
| language | de | en or de |
| handled_by | bot_then_agent | bot_only, bot_then_agent or agent_only |
| assigned_agent_id | ST05 | Empty if bot only |
| tags | e-invoice, rejected | Messy on purpose: some missing or wrong |
| escalated, jira_resolution | yes, works_as_designed | For "unnecessary escalation" |
| reopened | no | |
| csat | 3 | 1–5, sometimes empty |
| handle_minutes | 18 | Support agent time |

**messages**, one row per message:

| Field | Example | Notes |
|---|---|---|
| message_id | M000317 | |
| ticket_id | T00042 | |
| sequence | 2 | Order within the ticket |
| sender_type | bot | customer, bot or agent |
| staff_id | ST05 | Only for support agents |
| sent_at | 2025-03-14 09:13 | |
| text | "Ihre XRechnung konnte nicht…" | The message itself |
| content_id_cited | C007 | Which help article the bot used, if any |

The generator delivers the visible data as a **Zendesk-style export** (`01_code_or_coach/data/raw/zendesk_export.json`): tickets with their comments, tags, channel and satisfaction score. The tickets and messages tables together are the **standard ticket format**. Source adapters (Zendesk, CSV) convert any ticketing system into these two tables.

## Rules for all tables

- **Answer-side tables are never shown to the AI:** `answer_key`, `themes` and the `theme_id` column of `content` (the planted themes would spoil the theme-discovery test). Help article files carry no theme.
- **IDs, not names:** people appear only as IDs (U01234, ST05). Client companies get invented names.
- **Fake personal details only inside message text,** for example a made-up name or IBAN, so the redaction step has something to find.
- **Tenure is calculated, not stored:** staff have a start date, and their experience level is worked out at the time of each ticket.
- **Format:** CSV files with dates as YYYY-MM-DD, loaded into DuckDB for SQL and into Power BI.
