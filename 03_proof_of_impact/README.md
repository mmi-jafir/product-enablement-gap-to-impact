# Module 3: Proof of Impact

**Did the new help content actually work, or would the numbers have dropped anyway? A fair measurement says: yes on one theme, partly on the other, and it tells leadership what to do next.**

> **Demo:** 2-minute video coming. **Signature artifact:** the one-page [impact readout](deliverables/impact_readout.pdf) to Spendstone's leadership.
>
> **Status:** data, measurement, readout, weekly reminder workflow and the Power BI build kit (with its HTML preview) are done. Building the `.pbix` in Power BI Desktop is next.

## The business problem

[Module 2](../02_gap_to_guide/) published new content in February and March 2026 for two problems found in [Module 1](../01_code_or_coach/): approvals stuck while the approver is away (theme 4), and blocked invoices (theme 3). In April to June, tickets on both themes fell.

The easy conclusion is "the content worked". **It's also partly wrong.** Spendstone's clients bought about 12% less in 2026, so tickets fell on *every* theme, fixed or not. Measuring impact means separating what the content did from what would have happened anyway.

## What I found

| | Naive (this spring vs last spring) | **Fair** (vs 10 untouched themes) | Brief target | Result |
|---|---:|---:|---:|---|
| Theme 4: approver away | −50% | **−44%** | −40% | Met |
| Theme 3: blocked invoices | −24% | **−15%** | −25% | Partly met |

- **The naive comparison overstates both fixes**, by about ten points: the untouched themes fell 11% on their own.
- **Theme 4 met every target.** The bot now solves 63% of these chats (was 20%), and "bot couldn't answer" fell from 7 to 1. The missing article was the real gap.
- **Theme 3 met its escalation target** (unnecessary escalations 7 → 2) **but not its bot target** (35% against 45%). Most of these chats are about block reasons the *older* article C003 already covers, and the bot doesn't use it well. The next step is a bot fix, not more content.
- **The reminders work: +15 points** of approvers setting a substitute (95% range +6 to +24). This is the only true experiment: clients were split at random. A simple before-and-after would have claimed +30.
- **The training is too early to judge.** Wrong answers fell from 19% to 11% year on year, which looks like success. But while half the team was trained, trained and untrained agents each gave 1 wrong answer, in 6 and 5 tickets: far too few to show anything. The readout says so, and what it would take to know.

The [impact readout](deliverables/impact_readout.pdf) turns this into three decisions for leadership, each with a date.

## How it works

```mermaid
flowchart LR
    S[Spec: what changed,<br/>what effect is built in] --> G[Data generator<br/>Apr–Jun 2026]
    G --> C[Check: every planted<br/>finding present]
    G --> Q[SQL in DuckDB<br/>9 metrics]
    Q --> R[Impact readout<br/>one page]
    Q --> P[Power BI Impact page<br/>+ HTML preview]
    G --> N[n8n: weekly reminders<br/>to approvers and agents]
```

- **[Metric definitions](../docs/metric_definitions.md):** nine metrics. Each one has its business question, exact formula, **the trap to avoid**, and **what a leader should do** with the result.
- **SQL (DuckDB):** one file per group of metrics in [`sql/`](sql/). Each shows the naive comparison first, then the fair one. Results are saved in [`results/`](results/).
- **Two independent checks agree:** the data check (Python) and the measurement (SQL) produce the same numbers.
- **Weekly reminders (n8n):** every Monday, approvers who haven't set a substitute and agents who haven't done the training get a reminder. The workflow's send lists match the data exactly, person for person ([details](n8n/README.md)).

## Tools and why

| Tool | Why this one |
|---|---|
| **SQL in DuckDB** | Free and local, and it reads the CSV files directly. The numbers must be exact and auditable, so: plain SQL, no AI |
| **Python** | Generates the 2026 data from a written spec, and checks it |
| **n8n** (Cloud) | Only for the recurring job: the Monday reminders |
| **ReportLab** | The readout reuses Module 1's memo design, so all three documents look the same |

## How to run it

```
pip install pandas numpy duckdb reportlab openpyxl
python 03_proof_of_impact/data_generation/publish_module2_content.py   # C026-C029 into the help center
python 03_proof_of_impact/data_generation/make_2026_data.py            # the April-June 2026 data
python 03_proof_of_impact/data_generation/check_2026_data.py           # every planted finding present?
python 03_proof_of_impact/run_measurement.py                           # the 9 metrics in DuckDB
python 03_proof_of_impact/step_readout.py                              # the one-page readout
```

All in a few seconds, no API key needed. The reminder workflow is set up as described in [`n8n/README.md`](n8n/README.md).

## Limitations

- **The effects were designed.** The 2026 data was generated from a written [spec](spec_after.md), so Module 3 demonstrates the measurement method, not a real discovery. The spec is public, including the trap.
- **Small numbers.** Theme 4 has 16 and 8 tickets per quarter; the training comparison has 5 and 6. The readout flags these instead of hiding them.
- **Labels come from the answer key** (a perfect classifier), as in Module 1, until the AI labels exist.
- **No ticket texts for 2026.** The metrics only need structured fields, so no AI-written conversations were generated this time.
- **Reminders aren't really sent.** The workflow produces the send list; a real deployment would pass it to an in-app messaging service.

Built with AI assistance (Claude). Spendstone and all its data are fictional.

## Next steps

1. Build the Impact page in Power BI Desktop and add a screenshot of the real report here.
2. Teaching video (2 minutes).
3. With real data, the same method would answer the open question: does the matching training work? That needs two more quarters, or every new hire's first 50 tickets.
