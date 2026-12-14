# Approval record: C027, C028, C029 (EB-1)

| | |
|---|---|
| **Content** | C027 "No Release button on a blocked invoice?" (article), its bot answer, C028 quiz for support agents, C029 training for new support agents. English and German |
| **Brief** | EB-1 v1.1 |
| **Approver** | The analyst (in the role of Spendstone's head of enablement) |
| **Date** | 9 December 2026 |
| **Decision** | **Approved with one edit** (open question answered) |
| **Revision rounds before approval** | 2 (the cap): round 1 fixed a format problem found by the script; round 2 fixed 5 claims the AI check found stronger than the sources |

## Open questions answered

| Question from the agent | Answer | Where it was recorded |
|---|---|---|
| Can *Release blocked invoices* be given on its own, or only with the AP clerk role? | On its own, without the AP clerk role | `product_facts.md` (Releasing a blocked invoice) |

**Why this answer:** the product facts already say the permission belongs to "usually AP clerks", which implies others can have it.

## Edits made at approval

The `[NEEDS INPUT]` marker in the English article was replaced with the answer before the German version was written. No other changes. Final script checks passed (`08_final_check_en_terms.txt`, `06_check_de_terms.txt`).

## Observation for Product

German uses "Freigabe/freigeben" both for releasing a blocked invoice (C003) and for approving a request (C004, C012). The new content follows the existing German articles, but the double meaning may confuse German customers and the bot.

## Still to do before the content goes live

- Set the fictional publication date within the fix period (January–March 2026), when the Module 3 spec is written.
- Add C027, C028 and C029 to the `content` master table.
