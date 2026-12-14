# Approval record: C026 (EB-3)

| | |
|---|---|
| **Content** | C026 "Approver away? Set a substitute or ask for a reassignment" (English and German) and its bot answers |
| **Brief** | EB-3 v1.1 |
| **Approver** | The analyst (in the role of Spendstone's head of enablement) |
| **Date** | 9 December 2026 |
| **Decision** | **Approved with one edit** |
| **Revision rounds before approval** | 0 (both checks passed on the first draft) |

## Open questions answered

| Question from the agent | Answer | Where it was recorded |
|---|---|---|
| Does the substitute need approval rights for the same cost centres, or can any user be chosen? | The substitute must have the Approver role for the same cost centres | `product_facts.md` (Substitutes row) |

**Why this answer:** it is how approval tools usually work, and it fits the existing rule that every role applies to selected cost centres (roles and scope).

## Edits made at approval

The `[NEEDS INPUT]` marker was replaced with the answer, in both languages:
- EN: "Your substitute must have the Approver role for the same cost centres as you. If they don't, ask your finance admin to add it."
- DE: "Ihre Vertretung braucht die Freigaberolle für dieselben Kostenstellen wie Sie. Falls nicht, bitten Sie Ihren Finanzadministrator, sie hinzuzufügen."

No other changes. The script check was re-run on the final versions and passed (`08_final_check_*.txt`).

## Still to do before C026 goes live in the help center

- Set the fictional publication date within the fix period (January–March 2026), when the Module 3 spec is written.
- Add C026 to the `content` master table.
