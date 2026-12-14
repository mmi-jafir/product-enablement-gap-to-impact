# Data generator: how the synthetic Spendstone data is made

The generator turns the design files in `spendstone_world/` into data. It follows one rule:
**numbers by code, words by AI.** Plain Python sets everything that must match the spec exactly
(volumes, dates, who handled what, tags, fake personal details, the answer key). The LLM only
writes free text (help articles and ticket messages).

| Step | Script | AI? | Output | Status |
|---|---|---|---|---|
| 1 | [`01_make_master_data.py`](01_make_master_data.py) | No | clients, users, staff, themes, content, dates | ✅ Done |
| 2 | [`02_check_help_center.py`](02_check_help_center.py) | Written with Claude, checked by code | 25 help articles in English and German, plus `product_facts.md` | ✅ Done |
| 3 | [`03_build_ticket_skeletons.py`](03_build_ticket_skeletons.py) | No | one planned row per ticket ([`work/ticket_skeletons.csv`](work/ticket_skeletons.csv)), plus `generation_spec.csv` and [`tag_vocabulary.csv`](tag_vocabulary.csv) | ✅ Done |
| 4 | [`04_write_tickets.py`](04_write_tickets.py) | Yes | ticket and message text (`work/conversations.jsonl`); prompts in `prompts/`; guide in [`RUN_STEP4.md`](RUN_STEP4.md) | Ready to run |
| 5 | [`05_assemble_tables.py`](05_assemble_tables.py) | No | Zendesk-style export (`data/raw/`), answer key and record of inserted personal details (`data/answer_key/`) | ✅ Built, tested |
| 6 | [`06_validate_dataset.py`](06_validate_dataset.py) | No | `validation_report.md`: per-ticket checks, totals, and all 8 findings recalculated from the finished data | ✅ Built, tested |

**Worked sample:** [`sample/`](sample/) holds 10 conversations written by hand in the chat (with Claude) for the
10 hardest test tickets, plus the export, answer key and validation report steps 5 and 6 produce from them.
It shows the whole chain on real text before the full run. Steps 5 and 6 were also tested end to end
on 1,000 placeholder conversations: all per-ticket checks pass and all 8 findings are visible.

All settings live in [`config.py`](config.py). A fixed random seed makes every plain-code step repeatable.
LLM output can't be repeated exactly, so it is saved and committed: anyone can rebuild the
dataset without an API key.

**Run step 1** (from the repo root): `python 01_code_or_coach/data_generation/01_make_master_data.py`.
The script checks its own output against the spec and stops with an error if anything is off.

**What step 3 guarantees:** every total in the ticket spec, plus all 8 planted findings, measured the
same way the analysis will measure them. The script prints them and stops with an error if any is missing.

**Answer side:** `themes.csv` and the `theme_id` column of `content.csv` hold the planted themes and
must never be passed to the classifier or to theme discovery. Article files carry no theme.
[`work/ticket_skeletons.csv`](work/ticket_skeletons.csv) and [`tag_vocabulary.csv`](tag_vocabulary.csv) are answer side too: they contain the true
cause, handling and theme of every ticket.

**How the writer is prompted:** each ticket gets a "ticket card" describing the situation in plain
language ([`prompts/scenarios.csv`](prompts/scenarios.csv), [`prompts/instructions.csv`](prompts/instructions.csv), [`prompts/personas.csv`](prompts/personas.csv)), never the label
names, so the classifier can't succeed by matching words. Code fixes the order of messages, and every
answer is checked (format, order, language, placeholders, no leaked labels) before it is saved.

**Product facts:** [`spendstone_world/product_facts.md`](../../spendstone_world/product_facts.md) describes how Spendstone is designed to work,
including the two features that deliberately have no article (substitutes, supplier payment status).
It holds no bugs or causes, so it can be given to the classifier as product context.

**Help center check:** [`02_check_help_center.py`](02_check_help_center.py) confirms both languages exist and match the master
data, that the planted gaps (themes 4, 12, 15) are not covered by any article, that English and
German have the same structure, and that no personal data appears.

**Honesty note:** all data is synthetic and its patterns were designed on purpose. Company
names are invented; any resemblance to real companies is unintended.
