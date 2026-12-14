# EB-3 test run: Approver away

*Test run of the Module 2 agent, done step by step in a Claude chat on 9 December 2026, before the n8n build. The files are numbered in the order the steps ran. The n8n workflow will produce the same files automatically.*

| File | Step | Result |
|---|---|---|
| [`01_plan.json`](01_plan.json) | 1. Plan (prompt 1) | 7 points for 3 roles; outputs: article, bot answer |
| [`02_sources.md`](02_sources.md) | 2. Search (by hand in this test) | Facts from `product_facts.md` and C004; one point not covered by any source |
| [`03_draft_en.md`](03_draft_en.md) | 3. Draft (prompt 2) | Article C026 and bot answer in English, 1 `[NEEDS INPUT]` |
| `04_check_en_terms.txt` | 4a. Script check (`src/check_terms.py`) | Pass: menu names, numbers and bot answer length |
| [`04_check_en.json`](04_check_en.json) | 4b. AI claim check (prompt 3) | Pass: 12 claims supported, 1 needs input |
| [`05_draft_de.md`](05_draft_de.md) | 5. German version (prompt 4) | Article and bot answer in German |
| `06_check_de_terms.txt` | 5a. Script check, German | Pass: German menu names; numbers match the English |
| [`06_check_de.json`](06_check_de.json) | 5b. AI claim check, German (prompt 3) | Pass: same meaning as the English, 1 needs input |
| [`07_approval.md`](07_approval.md) | 6. Human approval | **Approved with one edit** (open question answered) |
| `08_final_check_*.txt` | Script check on the final versions | Pass, no open markers |

**No revision round was needed:** both checks passed on the first draft. The approved versions are in `../../approved/` (`en/C026.md`, `de/C026.md`, `bot_answers/`), and the decision is logged in [`../../evaluation/decision_log.csv`](../../evaluation/decision_log.csv).

**Test notes:** the script check was itself tested on a fake draft ("**Settings > Holidays**", "3 days", and a German "3 Arbeitstagen"); it caught all three. In this test the same model wrote and checked the drafts; the n8n version runs the check as a separate API call, and the README states the same-provider limitation.
