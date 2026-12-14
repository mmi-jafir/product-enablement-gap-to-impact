# Module 1: Code or Coach

**Why do customers need help, and should Product fix the software or Enablement teach the people?**

[![Diagnose page, HTML preview of the Power BI report](../dashboard/screenshots/html_preview_diagnose.png)](../dashboard/html_preview/index.html)

*The Diagnose page of the Power BI report (HTML preview, clickable). A 2-minute walkthrough video will be added here.*

> Every step is built and tested. The numbers on this page come from the answer key, so they show what a perfect classifier would find. The AI classification run (Anthropic API) is the last step outstanding. Once it runs, the business case, memos and dashboard refresh with the AI's labels, and the accuracy report is added.

---

## The business problem

Spendstone is a fictional Munich software company that sells spend and invoice management to about 120 mid-sized companies in Germany, Austria and Switzerland. Its support team answered 1,000 tickets in 2025, first through an AI bot and then through 12 support agents.

Leadership wants to know two things. Why do customers keep needing help? And who should act on it, Product (fix the software) or Enablement (better help content and training)? The support team can't answer from its own data, because the tags agents put on tickets turn out to be wrong or missing 30% of the time.

## What I did

```mermaid
flowchart LR
    subgraph Data["1 Build a realistic dataset"]
        A[Company, product facts<br/>and help center] --> B[1,000 planned tickets<br/>with hidden true labels]
        B --> C[Conversations<br/>written by an LLM]
    end
    subgraph Prep["2 Prepare"]
        D[Zendesk export<br/>to standard tables] --> E[Remove personal details<br/>before any AI call]
    end
    subgraph AI["3 Label with AI"]
        F[Summarise] --> G[Discover themes]
        G --> H{{Person curates<br/>the codebook}}
        H --> I[Classify cause<br/>and handling]
    end
    subgraph Check["4 Check"]
        J[AI vs answer key<br/>and vs a person]
    end
    subgraph Act["5 Recommend"]
        K[Business case] --> L[Backlog and<br/>two memos]
        K --> M[Power BI report]
    end
    C --> D
    E --> F
    I --> J --> K
```

1. I designed Spendstone, its product, 25 help articles in English and German, and a recipe for 1,000 tickets with eight patterns planted in them. Because every ticket's true cause is known, the AI's accuracy can be measured exactly. A known truth is what makes the evaluation honest ([data generator](data_generation/)).
2. Tickets are converted from a Zendesk-style export into standard tables, and names, email addresses, phone numbers and IBANs are removed before any text reaches an AI model ([notebook](notebooks/01_prepare_data.ipynb)).
3. One shared [decision rule](../docs/decision_rule.md) asks why the ticket happened (Code, Coach team, Coach users, Other, Unclear) and how well it was handled. An AI model applies it to every ticket; a person labels 150 of them independently, as a check.
4. A [business case](deliverables/business_case_summary.md) prices each theme (support time, engineering escalations, bot cost, revenue at risk) and splits its value between Product and Enablement by cause.
5. The results become [user stories](backlog/user_stories.md) for Product, [enablement briefs](backlog/enablement_briefs.md) for the content team, two one-page memos and a Power BI report.

I used fixed steps wherever the numbers have to be reliable, and AI only where judgement on text is needed, with a person checking the result.

## Key results

*Answer-key view. Synthetic data for a fictional company, with patterns designed on purpose.*

| Finding | Evidence |
|---|---|
| Product could address 28% of tickets, Enablement 57% | Of tickets with a known cause |
| The problems cost about €170k a year | €37k support cost plus €133k revenue at risk from unhappy clients, base case |
| Four product faults account for 77% of what product fixes can address | E-invoice validation, invoice reading, the SAP connector and duplicate detection, all with confirmed bugs |
| Three knowledge gaps cost about €66k a year | Blocked invoices, the new approval rules editor, approvers on holiday |
| One missing help article leaves the bot helpless | The bot could not answer in 49 of 80 "approver away" tickets |
| New support agents need targeted training | 34% wrong answers in their first three months (range about 23–47%), against 9–13% for others |
| Setup errors cluster early | 70% of them arrive in a client's first 90 days, against 4% of other tickets |
| Ticket tags can't be used for planning | 30% are wrong or missing, rising to half in two themes |
| Redaction works on the test cases | 2 of 2 inserted details caught on the sample, and 28 of 29 hand-written edge cases |

### Deliverables

| [Memo to the Head of Product](deliverables/memo_head_of_product.pdf) | [Memo to the Head of Enablement](deliverables/memo_head_of_enablement.pdf) |
|---|---|
| [![Memo to the Head of Product](deliverables/memo_head_of_product.png)](deliverables/memo_head_of_product.pdf) | [![Memo to the Head of Enablement](deliverables/memo_head_of_enablement.png)](deliverables/memo_head_of_enablement.pdf) |

Behind them sit the [business case](deliverables/business_case.xlsx) (a live Excel model with 399 formulas), the [evidence packs](backlog/evidence_packs.md) and the [Power BI build kit](../dashboard/).

## Tools, and why

| Tool | Used for | Why this one |
|---|---|---|
| Python (pandas) and Jupyter | Data generation, preparation, analysis | Every step can be rerun and reviewed; notebooks show results without running anything |
| Claude Sonnet 5.5 | Writing the ticket conversations, proposing themes | Strong writing and judgement for the tasks that need it |
| Claude Haiku 5.5 | Summarising and classifying 1,000 tickets | A well-defined, high-volume task; costs cents |
| Anthropic Batch API, structured output | All AI runs | Half price, safe to interrupt, and only allowed labels can come back |
| Excel | Business case | The format finance and leadership already use; every number is a live formula |
| Power BI | Diagnose report | The reporting tool most German companies use |
| ReportLab | The one-page memos | Generated from the data, so they refresh when the numbers change |

## How to run it

Without an API key, everything shown on this page can be rebuilt by running these commands from the repo root.

```
pip install -r requirements.txt
python 01_code_or_coach/data_generation/01_make_master_data.py
python 01_code_or_coach/data_generation/02_check_help_center.py
python 01_code_or_coach/data_generation/03_build_ticket_skeletons.py
python 01_code_or_coach/step8_business_case.py
python 01_code_or_coach/step9_evidence_packs.py
python 01_code_or_coach/step10_memos.py
```

With an Anthropic API key, the conversations and AI labels are produced by following [`RUN_STEP4.md`](data_generation/RUN_STEP4.md) and then [`RUN_MODULE1_AI.md`](RUN_MODULE1_AI.md). Total cost is under $10.

## Limitations

- The data is synthetic and its patterns were designed, so the project shows the method (classification, evaluation, prioritisation, business case), not the discovery of a real trend.
- Claude writes the tickets and Claude classifies them, so they may share habits. A test on real public forum posts is planned to measure accuracy on text no model wrote.
- The labelling rule includes worked examples from Spendstone's product areas, written by the same person who designed the data. This probably makes classification easier than it would be in practice ([more in the evaluation notes](evaluation/README.md)).
- The new-agent finding rests on 53 tickets, which is why its range is reported.
- Hourly rates, churn risk and fix rates in the cost model are stated assumptions, with low, base and high scenarios.
- The redaction is rule-based and misses names that are also everyday words. Production use would add a trained name recogniser such as Microsoft Presidio.

AI assistance (Claude, by Anthropic) was used throughout to write code, help articles and documentation. No data, structure or prompts from any employer were used.

## Next steps

1. Run the AI steps and replace the answer-key view with the AI's labels and an accuracy report.
2. **Done in [Module 2](../02_gap_to_guide/):** an AI agent turned briefs EB-3 and EB-1 into help articles, a quiz and training, approved by a person. Brief EB-2 (the approval rules editor) waits for this module's ticket texts.
3. **Done in [Module 3](../03_proof_of_impact/):** April to June 2026 measured against April to June 2025, compared with themes nobody touched. The approval editor wasn't fixed yet, so it isn't part of that comparison.

← Back to the [project overview](https://github.com/mmi-jafir/product-enablement-gap-to-impact)
