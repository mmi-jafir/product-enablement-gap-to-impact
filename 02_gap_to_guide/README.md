# Module 2: Gap to Guide

**An AI agent drafts the help content that closes known knowledge gaps. Code checks, a second AI check and a human approval make sure it's right.**

> **Demo:** 2-minute video coming after the first n8n Cloud run.
>
> **Status:** prompts, checks and the n8n workflow are built. Two of three briefs are approved. All results below come from step-by-step test runs in a Claude chat, plus a local end-to-end test of the workflow. The first run in n8n Cloud is next.

## The business problem

[Module 1](../01_code_or_coach/) found *why* Spendstone's customers open tickets, and turned the "Coach" causes into three **enablement briefs**: work orders that say what knowledge is missing and who needs it.

Closing those gaps by hand is slow. Every article must exist in English and German, match how the product really works, and also serve the support bot and the support team. One help article helps three groups at once, so a wrong one misleads three groups at once.

**Question:** how do we fill the gaps quickly *and* correctly?

## What I built, and what came out

| Brief (from Module 1) | Gap | What the agent produced |
|---|---|---|
| EB-3 | Approvals get stuck when the approver is on holiday, and no article explains the substitute feature | **C026** article + bot answer |
| EB-1 | Blocked invoices: customers can't find the Release button; new support agents escalate blocks that work as designed | **C027** short article + bot answer, **C028** quiz and **C029** training for support agents |
| EB-2 | The new approval rules editor confuses admins | Waiting for Module 1's full ticket texts |

Everything exists in English and German.

**Key results** ([full report](evaluation/content_quality_report.md))

| | |
|---|---|
| Errors caught by the checks before any human saw them | **8** (3 by code, 5 by the AI check) |
| Errors known to have reached approval | **0** |
| Facts the agent marked as missing instead of guessing | **2**, answered by me at approval |
| Quality score (correct, clear, complete) | **44 of 48** |
| Time saved vs writing by hand | about **9 hours** (range 4 to 14.5; assumptions stated) |

**Two findings worth more than the content itself:**
1. **The agent didn't write what wasn't needed.** EB-1's brief said article C003 lacked next steps. Checking the sources showed it already had them, so the customer article shrank to the one real gap. The effort went into training support agents, where the wrong answers came from.
2. **A wording problem for Product.** German uses "Freigabe" both for *releasing* a blocked invoice and for *approving* a request. Customers and the bot can mix them up.

## How it works

```mermaid
flowchart LR
    B[Brief from Module 1] --> P[Plan]
    P --> A[AI agent drafts<br/>searches sources itself]
    A --> S[Code check<br/>menu names, numbers]
    S --> C[AI claim check]
    C -->|fails, max 2 rounds| A2[Revise] --> S
    C -->|passes| G[German version<br/>+ both checks]
    G --> H{Human approval}
    H -->|approved| L[Saved to GitHub,<br/>logged]
    H -->|rejected or open question| X[Logged, not published]
```

The rule behind the design: **fixed steps where results must be reliable, an agent where the task is creative, and a human before anything goes live.**

- **The agent** only writes the first draft. It decides for itself what to look up, using two tools: keyword search and "read a source".
- **The code check** confirms every menu path and number appears in the sources exactly. A wrong button name sends a reader nowhere.
- **The AI claim check** reads the draft claim by claim and flags anything stronger than the sources. It caught "no Release button means no permission", which the support policy names as a possible bug.
- **Missing facts are never guessed.** The agent writes `[NEEDS INPUT: question]`, and nothing is published until a person answers it.
- **The approver's edits are checked again**, so a typo in a menu name can't slip in at the last step.

## Tools and why

| Tool | Why this one |
|---|---|
| **n8n** (Cloud) | Starts the run every quarter without a person, and pauses for the approval form. Used only for this recurring job |
| **Claude** (Sonnet) | Plans, drafts, checks and translates. One provider across the project: a limitation, stated below |
| **GitHub** | Single source of truth: the workflow reads briefs, sources and prompts from the repo and saves approved content back. "Goes live" means "lands in the repo" |
| **JavaScript / Python** | The code check, in both languages (n8n Cloud runs JavaScript); a test proves they give identical results |

No vector database: 25 articles don't need one.

## How to run it

Follow [`n8n/SETUP.md`](n8n/SETUP.md): an Anthropic key with a spending limit, a GitHub token limited to this repo, import the workflow, one test run in **test mode** (nothing is published). About 30 minutes. How the workflow was tested is in [`n8n/README.md`](n8n/README.md).

| Folder | What's inside |
|---|---|
| `briefs/` | The briefs the workflow reads, with status and content IDs |
| `prompts/` | The four prompts, in plain language |
| `drafts/` | Every step of each run: plan, sources, each draft version, each check, the approval record |
| `approved/` | The approved content, English and German |
| `evaluation/` | Decision log, scoring sheet, quality report |
| `n8n/`, `src/` | The workflow and the code check |

## Limitations

- **The same AI provider wrote and checked the content.** The code check and the human approval are the independent layers.
- **The sources are synthetic.** The test shows the agent stays faithful to a fixed source of truth, not that the content would be right for a real product.
- **Small sample:** two briefs, eight outputs so far.
- **Not yet run in n8n Cloud.** The workflow passed a local end-to-end test against a fake GitHub and Claude; the real run is next.
- **Time saved uses assumptions** for manual writing time and review time; the approval form now logs real review minutes.

Built with AI assistance (Claude). Spendstone and all its data are fictional.

## Next steps

1. First run in n8n Cloud on EB-3; compare with the chat result.
2. EB-2, once Module 1's ticket texts exist.
3. Replace assumed review times with logged ones.
4. **Module 3, Proof of Impact:** did the new content reduce tickets on these themes in April–June 2026, compared with themes that weren't fixed?
