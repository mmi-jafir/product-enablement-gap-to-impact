# From Gap to Impact: AI-Powered Product Enablement Loop

**How a support team finds its knowledge gaps, closes them with AI, and proves that it worked.**

A portfolio project in three parts, shown on Spendstone, a fictional software company. Each part answers one business question and ends in something a leader can act on.

[![Portfolio overview, 10 slides](presentations/assets/thumb_00_overview.png)](presentations/00_portfolio_overview.pdf)

Start with the [10-slide overview](presentations/00_portfolio_overview.pdf), which explains the whole project in five minutes. Each module also has its own walkthrough deck.

## The three parts

```mermaid
flowchart LR
    A["1 Code or Coach<br/>Find out why customers need help<br/>and who should fix it"] --> B["2 Gap to Guide<br/>An AI agent drafts the missing<br/>help content, a person approves"]
    B --> C["3 Proof of Impact<br/>Measure whether<br/>the fixes worked"]
    C -. next quarter .-> A
```

| Part | Business question | What it delivers | Status |
|---|---|---|---|
| [**1. Code or Coach**](01_code_or_coach/) | Why do customers need help, and should Product fix the software or Enablement teach the people? | Labelled tickets, a business case, two one-page memos, a Power BI report ([deck](presentations/01_code_or_coach.pdf)) | ✅ Built, AI run pending |
| [**2. Gap to Guide**](02_gap_to_guide/) | How do we close the knowledge gaps quickly and correctly? | Help articles in English and German, a quiz and staff training, drafted by an AI agent in n8n and approved by a person ([deck](presentations/02_gap_to_guide.pdf)) | ✅ Built, n8n Cloud run pending |
| [**3. Proof of Impact**](03_proof_of_impact/) | Did the fixes actually work? | A fair before-and-after comparison in SQL, a Power BI impact page, weekly reminders in n8n and a [one-page readout](03_proof_of_impact/deliverables/impact_readout.pdf) ([deck](presentations/03_proof_of_impact.pdf)) | ✅ Built, Power BI build pending |

## Results at a glance

| Module | Result |
|---|---|
| 1. Code or Coach | 28% of tickets with a known cause need a product fix, 57% better knowledge. The problems cost about €170k a year (base case). 30% of the tags support agents add are wrong or missing |
| 2. Gap to Guide | Two code-and-AI checks caught **8 errors before any person saw a draft**; none reached approval. Quality 44 of 48 points; about 9 hours saved against writing by hand (assumptions stated) |
| 3. Proof of Impact | Tickets fell 11% on themes nobody touched, so every result is compared with them. **Approvals: −44%** (target met). **Blocked invoices: −15%** (partly met; the bot, not the content, is the gap). **Reminders: +15 points** in a randomised experiment |

All results use the answer key (the "perfect classifier" view) until Module 1's AI run is done. Spendstone's patterns were designed, so these numbers demonstrate the method.

## Shared by all three parts

| Folder | What it holds |
|---|---|
| [`spendstone_world/`](spendstone_world/) | The fictional company, with its profile, product facts, ticket themes, data recipe and bilingual help center |
| [`dashboard/`](dashboard/) | One Power BI report with two pages (Diagnose, Impact), its build kit and a [clickable HTML preview]([[dashboard/html_preview/index.html](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)) |
| [`presentations/`](presentations/) | A walkthrough deck for the overview and for each part |
| [`docs/`](docs/) | The labelling rule, the data model and the [metric definitions](docs/metric_definitions.md) used everywhere |

## How it's built

I used fixed, repeatable code wherever numbers have to be reliable, and AI only where text needs judgement, with a person checking the result. Personal details are removed before any text reaches an AI model, and people data is reported by team and experience group only, never by individual.

## Honesty notes

- Spendstone is invented and all data is synthetic. Its patterns were designed on purpose, so the project demonstrates a method, not the discovery of a real trend.
- AI assistance (Claude, by Anthropic) was used to write code, help content and synthetic tickets. The same provider writes and classifies the tickets, which is why the classifier is also tested on real public forum posts.
- No data, structure or prompts from any employer were used.

## Still to do

The code, data and documents are complete. These steps need a person and accounts, and are stated in each module's README:

- Module 1: run the AI classification (about $5 to $10), then refresh the business case, memos, dashboard and decks.
- Module 2: the first run of the agent in n8n Cloud, and brief EB-2 once Module 1's ticket texts exist.
- Dashboard: build both pages in Power BI Desktop and add screenshots of the real report.
- A 2-minute teaching video per module (scripts in the decks' speaker notes).

## Author

**Md Muktadirul Islam Jafir**, Product Enablement, Analytics and AI.
I help teams adopt products and AI tools, and prove it worked with data.

[GitHub profile](https://github.com/mmi-jafir)
