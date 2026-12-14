# Module 2 Gap to Guide: design notes

*Agreed 9 December 2026. Nothing is built yet. These notes record the design so the build can start without redoing decisions. The README for this module is written at the end of Module 2.*

## What Module 2 does

Module 1 found three knowledge gaps (enablement briefs EB-1 to EB-3). Module 2 uses an AI agent to draft the content that closes them. A person approves every draft before anything goes live.

```mermaid
flowchart LR
    B[Enablement brief] --> P[1. Plan the claims]
    P --> S[2. Search sources]
    S --> D[3. Draft in English]
    D --> C[4. Check claims]
    C --> G[5. German version + check]
    G --> R{Problems found?}
    R -->|Yes, max 2 rounds| D
    R -->|No| A[6. Human approval form]
    A -->|Approved| L[Help center + content table]
    A -->|Edit or reject| X[Decision log]
```

## Inputs

| Brief | Topic | What the agent drafts |
|---|---|---|
| EB-3 | Approval stuck, approver away | Help article, bot answer |
| EB-1 | Invoice blocked in matching | Short "No Release button" article, bot answer, agent quiz, new-agent training |
| EB-2 | New approval rules editor | Troubleshooting article, bot answer, finance-admin training, agent quiz |

**Run order:** EB-3 first (no article exists and every fact is in the sources, so it is the cleanest test), then EB-1, then EB-2. EB-2 waits until its top three confusion points are confirmed from ticket text, which needs the full ticket texts from Module 1 step 4.

EB-T1 and EB-T2 are not agent inputs: they are actions for managers and appear in the enablement memo. EB-3's seasonal reminder is built in Module 3 (weekly nudges).

## Sources the agent may use

| Source | What it is |
|---|---|
| `spendstone_world/help_center/` | The 25 existing articles, English and German |
| [`spendstone_world/product_facts.md`](../spendstone_world/product_facts.md) | How the product is designed to work |
| [`spendstone_world/support_policy.md`](../spendstone_world/support_policy.md) | Support rules, such as when to escalate |

The agent never sees the `themes` table, the answer key or the ticket spec, because they hold the planted answers.

## Decisions

| Decision | Why |
|---|---|
| **Search:** the agent searches by itself with two tools (keyword search, read a source), no vector database | 25 articles don't need one; the tools make the drafting step a real agent, as the plan describes |
| **Unsupported claims** are marked `[NEEDS INPUT]`, never guessed | The agent applies facts and policy, it doesn't invent them |
| **Two-layer check:** a script checks that every menu path, number and permission name appears in the sources; a second AI call checks the remaining claims | Numbers by code, words by AI. In n8n Cloud the script runs as JavaScript ([`n8n/check_terms.js`](n8n/check_terms.js)), tested to match the Python version |
| **German** is translated from the checked English, then checked separately | Translation errors are a likely finding and should be measured on their own |
| **Revision** is capped at two rounds | Stops the loop from running away |
| **Approval:** n8n form with a pause (Wait node). Approve, edit or reject, with a reason, written to a decision log. Fallback: a review sheet, only if the form proves fiddly | Shows human control inside the workflow; the log doubles as evaluation data |
| **New content gets new content IDs;** existing articles stay untouched | Module 3 can track the new content separately |
| **n8n Cloud (personal account); files on GitHub.** The workflow reads briefs, sources and prompts from the repo and saves approved content back as commits | n8n Cloud can't reach local files; "goes live" means "lands in the repo" |
| **Test mode on by default;** nothing is published with an open question or if the approver's edits break the script check | Safe first runs; the human check can't be skipped by accident |
| **Each draft records the brief version** it came from | Brief numbers may change once Module 1's AI labels exist |
| **Second run:** the supplier-payment quick win (theme 15) is held back as a new brief | Shows the quarterly trigger picking up new work |

## Source check (9 December 2026)

| Claim in the briefs | Result |
|---|---|
| EB-3: substitutes under **Profile > Out of office**; **Reassign** by finance admins | Supported (`product_facts.md`) |
| EB-3: reminder to the approver after 2 working days | Supported (C015) |
| EB-3: does the substitute need approval rights for the same cost centres? | Not in sources: agent must flag |
| EB-1: next steps per block reason, release with a reason, automatic re-check | Supported, and already in C003 |
| EB-1: can *Release blocked invoices* be granted on its own? | Not in sources: to confirm at approval |
| EB-1: when to escalate | Supported (`support_policy.md`) |
| EB-2: rule order, drafts until **Publish**, **Test a rule**, approval step types | Supported (C004) |

**Finding:** EB-1's original brief said C003 lacks next steps. It doesn't: C003 already has a "what to do" table. The brief was corrected (v1.1), and the customer article was shrunk to the one real gap. The bot's 21 "couldn't answer" cases on this theme point to the bot not finding or using C003.

**Minor wording difference to watch:** `product_facts.md` says the first approval step is the cost centre owner, while C004 lets a rule's steps start with a role or named person and uses the cost centre owner when no rule matches. Not a contradiction for EB-2, but the agent should follow C004's wording for the editor.

## Steps left

1. ~~Inputs: escalation rule, C004~~ done.
2. ~~Test the agent's prompts in the chat~~ done for EB-3 and EB-1 (9 Dec 2026): see [`drafts/EB-3/README.md`](drafts/EB-3/README.md) and [`drafts/EB-1/README.md`](drafts/EB-1/README.md). EB-2 waits for full ticket texts.
3. ~~Build the workflow in n8n~~ built and tested end to end in a local n8n against a fake GitHub and Claude (9 Dec 2026): see [`n8n/README.md`](n8n/README.md). **Still to do:** the first run in n8n Cloud with the real API ([`n8n/SETUP.md`](n8n/SETUP.md)).
4. Run on EB-3, EB-1, EB-2; review and score drafts; write [`evaluation/content_quality_report.md`](evaluation/content_quality_report.md).
5. README, teaching video script and walkthrough deck.
