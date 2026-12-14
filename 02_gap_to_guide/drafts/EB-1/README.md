# EB-1 test run: Invoice blocked in matching

*Test run of the Module 2 agent, done step by step in a Claude chat on 9 December 2026, before the n8n build. Files are numbered in the order the steps ran.*

| File | Step | Result |
|---|---|---|
| [`01_plan.json`](01_plan.json) | 1. Plan (prompt 1) | 8 points for AP clerks, finance admins and support agents; 4 outputs |
| [`02_sources.md`](02_sources.md) | 2. Search (by hand in this test) | Facts from `product_facts.md`, C003 and `support_policy.md`; one point and the German names not covered |
| [`03_draft_en_v1.md`](03_draft_en_v1.md) | 3. Draft (prompt 2 v1.1) | C027 short article, bot answer, C028 agent quiz, C029 training; 1 `[NEEDS INPUT]` |
| `04_check_en_terms_v1.txt` | 4a. Script check | **3 problems:** bold answer letters in the quiz key read as menu names |
| [`03_draft_en_v2.md`](03_draft_en_v2.md) | Revision round 1 | Answer key format fixed |
| `04_check_en_terms_v2.txt` | 4a. Script check | Pass |
| [`04_check_en_v2.json`](04_check_en_v2.json) | 4b. AI claim check (prompt 3) | **5 unsupported claims:** three statements stronger than the sources, one team rule that is in no source, one invented reason |
| [`03_draft_en.md`](03_draft_en.md) | Revision round 2 (final English, v3) | The 5 claims rephrased or removed |
| `04_check_en_terms.txt`, [`04_check_en.json`](04_check_en.json) | Checks on v3 | Pass, 1 needs input |
| `08_final_check_en_terms.txt` | Script check after the open question was answered | Pass, no open markers |
| [`05_draft_de.md`](05_draft_de.md) | 5. German version (prompt 4) | All four outputs in German, using the names from the German C003 and C012 |
| `06_check_de_terms.txt` | 5a. Script check, German | Pass: German menu names; numbers match the English |
| [`06_check_de.json`](06_check_de.json) | 5b. AI claim check, German | Pass, with one observation for Product (see below) |
| [`07_approval.md`](07_approval.md) | 6. Human approval | **Approved with one edit** (open question answered) |

**Approved versions:** `../../approved/` (`en/` and `de/` C027–C029, `bot_answers/C027_*`); decision logged in [`../../evaluation/decision_log.csv`](../../evaluation/decision_log.csv).

**What this run shows:** two revision rounds were needed (the cap), and each check layer caught a different kind of error. The script caught a format problem; the AI check caught claims that sounded right but went further than the sources, such as "no Release button means no permission" when the support policy names exactly that case as a possible bug.

**Open question answered (9 Dec 2026):** *Release blocked invoices* can be given on its own, without the AP clerk role. Recorded in `product_facts.md`.

**Observation for Product:** German uses "Freigabe/freigeben" both for releasing a blocked invoice and for approving a request. The drafts follow the existing German articles, but the double meaning may confuse German customers and the bot.

**Script fixes during this run:** `check_terms.py` read "003" in the article ID C003 as a number, and cleaned headings differently in English and German. Both fixed; EB-3 was re-checked and still passes, and the fake-draft tests are still caught.
