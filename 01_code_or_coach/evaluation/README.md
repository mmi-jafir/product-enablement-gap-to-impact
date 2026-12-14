# Evaluation

| File | What it shows | Status |
|---|---|---|
| [`redaction_cases.csv`](redaction_cases.csv) | 29 hand-written edge cases for the redaction step | ✅ |
| [`sample_redaction_report.md`](sample_redaction_report.md) | Redaction on the worked sample: inserted details caught, over-redaction, edge cases | ✅ |
| [`sample_accuracy_report.md`](sample_accuracy_report.md) | Tag reliability on the worked sample (no AI needed) | ✅ |
| [`sample_hand_labelling_sheet.xlsx`](sample_hand_labelling_sheet.xlsx) | The hand-labelling sheet, shown on the 10 sample tickets | ✅ format |
| `accuracy_report.md` | AI vs answer key, English vs German, person vs AI, prompt v1 vs v2 | After the AI runs |

## Known limits of this evaluation (stated up front)

- **Same provider.** The tickets were written by one Claude model and are classified by another. They may share habits, which could make classification look easier than on real tickets. The reality check on real public forum posts is the counterweight, and its accuracy is reported separately.
- **Shared examples.** The labelling rule ([`docs/decision_rule.md`](../../docs/decision_rule.md)) contains worked examples from Spendstone's product areas. A real team's guide would too, but here the same person designed both the data and the examples. That probably makes the task easier than in real life.
- **Designed patterns.** The answer key is exact because the data is synthetic. Accuracy here measures how well the method recovers designed patterns, not how it would do on any real company's tickets.
