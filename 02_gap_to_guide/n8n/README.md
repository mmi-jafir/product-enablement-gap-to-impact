# The Gap to Guide workflow (n8n)

One n8n workflow runs the whole Module 2 loop: it picks up an enablement brief, lets an AI agent draft the content, checks it twice, translates it, waits for a person to approve it, and saves the result to GitHub.

```mermaid
flowchart LR
    T[Every quarter<br/>or Run now] --> L[Load briefs, sources,<br/>prompts from GitHub]
    L --> P[Plan<br/>prompt 1]
    P --> A[AI agent drafts<br/>prompt 2 + search tools]
    A --> S[Script check]
    S --> C[Claim check<br/>prompt 3]
    C -->|fails, max 2 rounds| R[Revise<br/>prompt 2]
    R --> S
    C -->|passes| G[German<br/>prompt 4 + both checks]
    G --> F[Approval form<br/>workflow pauses]
    F --> W[Save to GitHub]
```

| File | What it is |
|---|---|
| [`gap_to_guide_agent.json`](gap_to_guide_agent.json) | The workflow. Import it into n8n (see [`SETUP.md`](SETUP.md)). No credentials inside |
| [`check_terms.js`](check_terms.js) | The script check in JavaScript, as used in the workflow's Code nodes (n8n Cloud can't run Python) |
| [`test_check_terms.js`](test_check_terms.js) | Proves [`check_terms.js`](check_terms.js) and [`../src/check_terms.py`](../src/check_terms.py) give the same results on all drafts and fake drafts |
| `test_drafts/` | Fake drafts the checks must catch (a made-up menu name, wrong numbers, a too-long bot answer) |
| [`SETUP.md`](SETUP.md) | Click-by-click setup in n8n Cloud |

## Where AI is used, and where it isn't

| Step | How | Why |
|---|---|---|
| Plan, claim checks, revision, German | A fixed call to Claude with a written prompt | Same steps every time, easy to audit |
| First draft | An **AI agent** with two tools (`search_sources`, `read_source`). It decides what to look up | The open-ended, creative part |
| Script check, approval rules, saving | Plain code | Menu names, numbers and "nothing published without approval" must be exact |

## Safety rules built in

- **Nothing is published without a person.** The workflow pauses at the approval form.
- **Nothing is published with open questions.** If any `[NEEDS INPUT]` marker is left, the content is not saved as approved.
- **Edits are re-checked.** The script check runs again on the approver's final texts; if an edit breaks a menu name or number, nothing is published.
- **Test mode** (on by default) saves everything to `02_gap_to_guide/test_runs/` and leaves approved content and the decision log alone.
- **No credentials in the repo.** The Anthropic key and the GitHub token live only in n8n. The GitHub token can reach this one repo only.

## How it was tested

The workflow was run end to end in a local copy of n8n (version 1.123) against a fake GitHub and a fake Claude that replied with the real EB-3 texts. The fake claim check failed the first draft on purpose, to test the revision loop.

| Test | Result |
|---|---|
| Load from GitHub, plan, agent with tools, checks, revision loop, German | Correct order; the agent searched once and read two sources; one revision round, then pass |
| Approval form | Shows the check summary, the open questions and both texts for editing |
| Test mode, approved | Files only in `test_runs/` |
| Real mode, approved with answers | Article and bot answer filed in both languages, run log saved, decision log row added; German characters intact |
| Approved with a question left open | Not published; logged as `not_published_open_questions` |
| Rejected | Not published; logged as `rejected` |
| Approved again (files already exist) | Files updated correctly |
| No brief ready | Stops after loading, no call to Claude |
| Review minutes typed into the form | Saved in the decision log and the run log |

**Not yet tested:** a run in n8n Cloud with the real Claude API and the real GitHub repo. That is the first step in [`SETUP.md`](SETUP.md).
