# Worked sample: 10 tickets, end to end

These 10 tickets are the hardest cases in the dataset: a German DATEV ticket, the bot's knowledge gap, a new agent's wrong answer, an unnecessary escalation, a vague "Unclear" ticket, a contract question disguised as a bug report, an IBAN for the redaction test, a ticket with too many back-and-forths, and a bug escalated by email.

| File | What it is |
|---|---|
| [`sample_conversations.jsonl`](sample_conversations.jsonl) | The 10 conversations, **written by hand in the chat with Claude**, following each ticket card exactly. They passed the same checks as the API-written ones will. |
| [`sample_zendesk_export.json`](sample_zendesk_export.json) | What step 5 builds from them: the visible, Zendesk-style export |
| [`sample_answer_key.csv`](sample_answer_key.csv) | The hidden truth for these tickets (never shown to the classifier) |
| [`sample_pii_truth.csv`](sample_pii_truth.csv) | The fake personal details step 5 inserted, and where |
| [`sample_validation_report.md`](sample_validation_report.md) | Step 6's checks on the sample |

To rebuild from the repo root: `python 01_code_or_coach/data_generation/05_assemble_tables.py --sample`, then `06_validate_dataset.py --sample`.
