# Spendstone: company profile

*Spendstone is a fictional company created for this portfolio. Any resemblance to real companies is unintended.*

## At a glance

| | |
|---|---|
| **What it sells** | Spend and invoice management software (SaaS) |
| **Founded / HQ** | 2019, Munich |
| **Employees** | About 150 |
| **Clients** | About 120 mid-sized companies in Germany, Austria and Switzerland (200–2,000 employees each) |
| **Average contract** | About €70k per client per year, so roughly €8.5M in annual revenue |
| **Languages** | English and German |

## What the product does

Spendstone covers the journey from "I need to buy something" to "the invoice is paid and booked":

```mermaid
flowchart LR
    A[Purchase request] --> B[Approval]
    B --> C[Purchase order]
    C --> D[Invoice arrives]
    D --> E[Invoice matched to order]
    E --> F[Booked in accounting]
```

| Module | What it does |
|---|---|
| **Purchase Requests** | Employees request purchases in a simple form |
| **Approval Workflows** | Requests are routed to the right manager, based on amount and cost centre |
| **Invoice Capture** | AI reads invoices from PDFs and e-invoices (XRechnung, ZUGFeRD) |
| **Invoice Matching** | Checks each invoice against its order and delivery, within set tolerances |
| **Supplier Portal** | Suppliers upload invoices and update their own details |
| **Accounting Integrations** | Sends finished records to DATEV, SAP or Microsoft Dynamics |

## Who uses it at a client company

| Role | Typical task |
|---|---|
| Requester | Asks to buy something |
| Approver | Approves or rejects requests |
| Accounts payable clerk | Checks and releases invoices |
| Finance admin | Sets up rules, users and integrations |
| Supplier (external) | Sends invoices through the portal |

## How support works

```mermaid
flowchart LR
    Q[Customer question] --> Bot[AI bot answers from help center]
    Bot -->|Solved| Done[Closed]
    Bot -->|Not solved| Agent[Support agent]
    Agent -->|Solved| Done
    Agent -->|Product problem| Eng[Engineering via Jira]
```

- **Help center:** about 25 articles, each in **English and German**. It opens in English by default, and users can switch to German.
- **AI bot:** answers in the in-app chat, 24/7, in the language the customer writes in, using the matching article version.
- **Support agents:** 12 people in two teams. *Core* handles requests, approvals and the supplier portal; *Finance & Integrations* handles invoices, matching and accounting. Experience is worked out at the date of each ticket: new (0–3 months), 3–12 months, or more than 12 months. Four agents joined during 2025 (February, April, June, August; three of them in Finance & Integrations), four joined in 2024, and four have been there since before 2024. Five speak German (three in Finance & Integrations, two in Core).
- **Implementation consultants:** 6 people (two of them joined in late 2024 and early 2025) who set up new clients over 8–12 weeks: approval rules, matching tolerances and accounting connections. Mistakes here create "Coach team" tickets later.

## Recent product changes

These three releases give the ticket data a story, with spikes of questions after each one:

| When | Change |
|---|---|
| Month 3 (3 March 2025) | E-invoice support launched (XRechnung, ZUGFeRD) |
| Month 6 (2 June 2025) | Approval rules editor redesigned |
| Month 9 (1 September 2025) | New SAP connector released |

## Clients at a glance

120 clients: 80 in Germany, 22 in Austria, 18 in Switzerland. Accounting systems: 60 DATEV, 36 SAP, 24 Microsoft Dynamics. 35 clients went live during 2025, so their first 90 days fall inside the diagnose period.

## Scale of the dataset

About 1,000 support conversations over 12 months, including those the bot solved alone, with about 20% in German. A real company of this size would have more; the README names this as a simplification.
