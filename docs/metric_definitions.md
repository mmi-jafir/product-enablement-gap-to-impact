# Metric definitions

*How Module 3 measures whether the Module 2 content worked. One entry per metric: what it means in business terms, the exact formula, where the data comes from, the trap to avoid, and what a leader should do with the result. The SQL for each metric lives in `03_proof_of_impact/sql/` (file named in each entry).*

## Ground rules for every metric

- **Same quarter, both years.** Always April–June 2026 against April–June 2025, so seasons can't explain a difference. A ticket belongs to the quarter of its `created_at`.
- **Naive first, then fair.** Each before/after number is shown next to its fair version, with the gap between them explained.
- **Fixed themes** are 3 (invoice blocked in matching) and 4 (approval stuck, approver away). **Control themes** are 2, 6, 7, 9, 10, 11, 12, 13, 14 and 15: not fixed and comparable in both years. Themes 1, 5 and 8 are left out of the control, because launches in 2025 make their spring 2025 numbers untypical.
- **Groups, never people.** Support agents are reported by training wave, customers by nudge group. No result names a person.
- **Small numbers are flagged.** Any rate based on fewer than 10 tickets is shown with its count and marked "too few to judge".
- **Labels come from the answer key** ("perfect classifier" view, as in Module 1) until the AI labels exist.

---

## M1. Tickets per theme

| | |
|---|---|
| **Question** | How many support tickets did customers raise on each problem? |
| **Formula** | Count of tickets per theme in the quarter |
| **Data** | `tickets` + `answer_key` (theme) |
| **SQL** | `01_volumes.sql` |
| **Trap** | A fall can come from anything that lowers activity, such as clients buying less. On its own it proves nothing about the fix (see M2) |
| **Act on it** | Use it to size problems, not to judge fixes |

## M2. Fair change in tickets (fixed vs control themes)

| | |
|---|---|
| **Question** | How much did the content reduce tickets, beyond what happened anyway? |
| **Formula** | **Naive change** = tickets 2026 ÷ tickets 2025 − 1, for a fixed theme.<br>**Control change** = the same, for all control themes together.<br>**Fair change** = (1 + naive change) ÷ (1 + control change) − 1 |
| **Example** | A theme falls from 16 to 8 tickets (naive −50%) while control themes fall 11%. Fair change = 0.50 ÷ 0.89 − 1 = **−44%**: the content explains about −44%, the general drop the rest |
| **Data** | `tickets` + `answer_key` |
| **SQL** | `02_fair_change.sql` |
| **Trap** | The control must not be affected by the fix. Themes 3 and 4 content doesn't touch the control themes, so it isn't |
| **Act on it** | Compare the **fair** change with the brief's target. Met: keep the content and move on. Partly met: find out what is still missing before writing more content |

## M3. Bot resolution rate

| | |
|---|---|
| **Question** | How often does the bot solve the problem without a person? |
| **Formula** | Bot-only tickets ÷ chat tickets (email tickets never reach the bot, so they don't count) |
| **Data** | `tickets` (`handled_by`, `channel`) + `answer_key` |
| **SQL** | `03_bot_and_handling.sql` |
| **Trap** | Compare it with the control themes' rate in both years: if every theme's rate rose, the bot got better, not the content |
| **Act on it** | Below target although the article exists: the bot isn't finding or using it. That's a task for Product (bot retrieval), not for more content |

## M4. Knowledge-base gaps ("bot couldn't answer")

| | |
|---|---|
| **Question** | How often did the bot hand over a general question that a help article should answer? |
| **Formula** | Count of tickets with handling `bot_couldnt_answer`, per theme |
| **Data** | `answer_key` (`handling`) |
| **SQL** | `03_bot_and_handling.sql` |
| **Trap** | Hand-overs that *need* a person (for example changing a client's settings) are labelled "handled well", not counted here (decision rule) |
| **Act on it** | Still high after publishing: check whether the article answers the question customers actually ask |

## M5. Unnecessary escalations

| | |
|---|---|
| **Question** | How often did support send a ticket to engineering that turned out to be "works as designed"? |
| **Formula** | Count of tickets with handling `unnecessary_escalation` (escalated, closed by engineering as works as designed) |
| **Data** | `answer_key` (`handling`); `tickets` (`escalated`, `jira_resolution`) as a cross-check |
| **SQL** | `03_bot_and_handling.sql` |
| **Trap** | Real bugs are escalated correctly and must not be counted |
| **Act on it** | Each one costs engineering time. Above target: refresh the escalation rule in the agent training |

## M6. Support agents' wrong-answer rate, by training status

| | |
|---|---|
| **Question** | Do trained agents give fewer wrong answers on blocked invoices than similar agents not yet trained? |
| **Formula** | Tickets with handling `wrong_answer_agent` ÷ agent-handled tickets (`handled_by` is not `bot_only`), theme 3, per group. A ticket counts as "trained" if its `created_at` is on or after the agent's `training_completed` date for C029 |
| **Fair comparison** | 1 April – 24 May 2026, when wave 1 was trained and wave 2 not yet. The waves have the same experience mix |
| **Data** | `tickets`, `answer_key`, `learning_events` (`training_completed`) |
| **SQL** | `04_training_waves.sql` |
| **Trap** | Comparing 2026 with 2025 mixes training with everything else that changed. And with a handful of tickets per wave, one ticket swings the rate by 15–20 points |
| **Act on it** | Too few tickets to judge (likely in one quarter): don't claim an effect. Keep the training, and say what would confirm it, such as two more quarters or every new hire's first 50 tickets |

## M7. Feature adoption: approvers who set a substitute

| | |
|---|---|
| **Question** | Do approvers use the substitute feature, so their requests don't get stuck? |
| **Formula** | Approvers with at least one `substitute` use in the quarter ÷ approvers. Approvers = users with role `approver` created before 1 April 2025, so both years compare **the same people** |
| **Data** | `monthly_usage` (`feature = substitute`), master data `users` |
| **SQL** | `05_adoption_and_nudges.sql` |
| **Trap** | Comparing approvers who read the article with those who didn't is unfair: readers are the more engaged users anyway. Use M8 instead |
| **Act on it** | This is the behaviour that prevents theme-4 tickets. Rising: the fix works at the root |

## M8. Nudge effect (randomised pilot)

| | |
|---|---|
| **Question** | Does the weekly reminder make more approvers set a substitute? |
| **Formula** | Adoption (M7) in group A minus adoption in group B, April–June 2026. Groups were assigned to clients at random; A got weekly nudges from 4 May, B gets them from July |
| **Data** | `nudge_pilot`, `monthly_usage`, `users` |
| **SQL** | `05_adoption_and_nudges.sql` |
| **Trap** | The naive "effect" (group A in 2026 vs all approvers in 2025) mixes the nudge with the article and with everything else that changed |
| **Act on it** | Positive: roll the nudge out to group B as planned. This is the only comparison in Module 3 that is a true experiment, so it is the strongest evidence |

## M9. Content reach

| | |
|---|---|
| **Question** | Is the new content reaching people? |
| **Formula** | **Readers:** distinct users with an `article_view` of C026 or C027 since publication.<br>**Bot use:** share of bot chats on themes 3 and 4 whose bot message cites C026 or C027 (`content_id_cited`) |
| **Data** | `learning_events`, `messages_2026` |
| **SQL** | `06_content_reach.sql` |
| **Trap** | Reach is not impact. Many readers and no fewer tickets means the content doesn't solve the problem |
| **Act on it** | Low reach and few fewer tickets: promote the content (nudges, bot) before rewriting it |

## Context: client activity

| | |
|---|---|
| **Question** | Did clients use Spendstone more or less than last year? |
| **Formula** | Sum of `purchase_requests` uses, April–June 2026 ÷ April–June 2025 |
| **Data** | `monthly_usage` |
| **SQL** | `01_volumes.sql` |
| **Why it's here** | It explains the general drop in M1 and why M2's fair comparison is needed |
