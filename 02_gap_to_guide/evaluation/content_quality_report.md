# Content quality report: Gap to Guide

**Version 1, 9 December 2026.** Covers the two briefs approved so far (EB-3, EB-1), produced in step-by-step test runs in a Claude chat. Scores were suggested by Claude and confirmed by the analyst without changes (`scoring_sheet.csv`). Time figures use stated assumptions until n8n runs log real review times.

## Bottom line

The agent produced **4 pieces of bilingual content** (8 outputs, plus bot answers) that close the gaps in briefs EB-3 and EB-1. The two check layers caught **8 errors before any human saw the drafts**; no known error reached approval. Quality score: **44 of 48 points**. Estimated time saved: about **9 hours** in the base case (range 4 to 14.5).

## What was produced

| Brief | Gap | Content | Revision rounds |
|---|---|---|---|
| EB-3 | No help for approvers on holiday | C026 article + bot answer | 0 |
| EB-1 | Blocked invoices, missing Release button, wrong escalations | C027 short article + bot answer, C028 agent quiz, C029 new-agent training | 2 |

## Quality scores (0 = no, 1 = partly, 2 = yes; per output and language)

| | Correct | Clear | Complete |
|---|---:|---:|---:|
| C026 article (EN, DE) | 2, 2 | 2, 2 | 2, 2 |
| C027 short article (EN, DE) | 2, 2 | 1, 1 | 2, 2 |
| C028 agent quiz (EN, DE) | 2, 2 | 2, 2 | 1, 1 |
| C029 training (EN, DE) | 2, 2 | 2, 2 | 2, 2 |
| **Total (of 16 each)** | **16** | **14** | **14** |

The lost points: C027 refers to C003 by title instead of linking it (and German "Freigabe" can be misread); C028 doesn't test the block reason *Quantity difference*. Both are small fixes for the next version.

## Where errors were caught

| Caught by | EB-3 | EB-1 | What it caught |
|---|---:|---:|---|
| Script check (layer 1) | 0 | 3 | Bold quiz-answer letters read as menu names (format) |
| Claim check (layer 2) | 0 | 5 | Claims stronger than the sources, e.g. "no Release button means no permission", which the support policy names as a possible bug |
| Approver | 1 | 1 | Open questions the agent marked instead of guessing |
| **Slipped through** | **0** | **0** | None known |

**Why two layers:** each caught a different kind of error. Code is exact on names and numbers; the AI check catches wording that sounds right but goes further than the sources.

## Time saved (assumptions, low / base / high)

| | Low | Base | High |
|---|---:|---:|---:|
| Writing by hand, both briefs, both languages¹ | 5.5 h | 10 h | 15 h |
| Agent run + human review² | 1.5 h | 1 h | 0.5 h |
| **Time saved** | **4 h** | **9 h** | **14.5 h** |

¹ Assumed per bilingual output: article 1.5–4 h (short article 1–3 h), bot answer 0.25–0.75 h, quiz 1–2.5 h, training 1.5–4 h, including fact-finding and translation. ² Review time not measured in the chat runs: 15–45 minutes per brief assumed. The n8n approval form now logs real review minutes, which will replace this assumption. One-off setup time is not included.

## Findings

1. **The agent didn't write what wasn't needed.** EB-1's brief said C003 lacked next steps; checking the sources showed it already had them. The customer article shrank to the one real gap, and the effort moved to agent training, where the wrong answers were.
2. **A terminology problem for Product.** German uses "Freigabe/freigeben" both for releasing blocked invoices and for approving requests.

## Limitations

- **Same model wrote and checked** the drafts (in n8n, the check is a separate call but the same provider). The human approval and the code check are the independent layers.
- **Synthetic sources:** the test shows the agent stays faithful to a fixed source of truth, not that the content is right for a real product.
- **Small sample:** 2 briefs, 8 outputs. EB-2 and the n8n runs will add more.

## Next steps

Run EB-3 in n8n Cloud and compare with the chat result; run EB-2 once its ticket texts exist; replace assumed review times with logged ones; fix the two small gaps in C027 and C028 in the next version.

*Method: scores per `scoring_sheet.csv` (suggested by Claude, confirmed by the analyst); errors from the run trails in `drafts/EB-1/` and `drafts/EB-3/`; decisions from `decision_log.csv`.*
