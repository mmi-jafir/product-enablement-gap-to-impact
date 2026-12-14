# Evaluation data for Module 2

[`decision_log.csv`](decision_log.csv) has one row per agent run that reached the approval step. The n8n workflow adds a row automatically after each decision (not in test mode). The first two rows come from the test runs done step by step in a Claude chat.

| Column | Meaning |
|---|---|
| `date` | Date of the run |
| `brief` | Brief ID and version |
| `content_id` | Content IDs of the outputs (the bot answer is stored with its article's ID) |
| `outputs` | What was created |
| `languages` | Always `en;de` |
| `revision_rounds` | How often the agent revised its English draft after a failed check (cap: 2) |
| `script_check` | Layer 1 (menu names, numbers) on the final texts, both languages: `pass` or `fail` |
| `ai_check` | Layer 2 (Claude claim check) on the last English and German drafts: `pass` or `fail` |
| `needs_input_markers` | Open questions the agent marked in the English draft instead of guessing |
| `needs_input_answered` | How many of them the approver answered |
| `decision` | `approved`, `approved_with_edit`, `rejected`, `not_published_open_questions` (a question was left unanswered) or `not_published_final_check_failed` (the approver's edits broke a menu name or number) |
| `edits_at_approval` | Number of outputs the approver changed, counted per language (answering one question in the English and German article counts as 2) |
| `reason` | The approver's comment |
| `review_minutes` | Minutes the approver spent reviewing, typed into the approval form (empty for the two chat runs, which weren't timed) |

The full trail of each run (plan, sources the agent read, every draft version, every check) is in `drafts/<brief>/run_<time>.json`.

## Scoring sheet

[`scoring_sheet.csv`](scoring_sheet.csv) scores every approved output, per language, on three questions (0 = no, 1 = partly, 2 = yes):

- **Correct:** does every fact match the sources?
- **Clear:** could a busy finance clerk or support agent act on it right away?
- **Complete:** does it cover everything the brief said was missing?

Claude suggests a score with a one-line reason; the analyst confirms or changes it (`scored_by`). Scores count only once the analyst has confirmed them, because Claude also wrote the drafts.
