# Business case: summary

> **Data: answer key, the "perfect classifier" view.** These numbers show what the model produces if every ticket were labelled correctly. They will be refreshed with the AI's labels once the classification has run. Synthetic data; the cost rates are assumptions (see the *Assumptions* sheet).

Full model with live formulas: [`business_case.xlsx`](business_case.xlsx)

## Headline (per year)

| | Low | Base | High |
|---|---:|---:|---:|
| Tickets | 1,000 | 1,000 | 1,000 |
| Support cost (time, escalations, bot) | €37,256 | €37,256 | €37,256 |
| Revenue at risk (unhappy clients, each counted once) | €44,285 | €132,855 | €265,710 |
| Cost of the problems | €81,541 | €170,111 | €302,966 |
| Savings if every theme is fixed | €26,506 | €88,759 | €217,847 |
| Savings as share of the cost | 33% | 52% | 72% |

Support time is a small part of the cost at this synthetic volume (1,000 tickets a year); most of it is the revenue at risk from unhappy clients. The *volume multiplier* on the Assumptions sheet scales the support side to a more realistic ticket volume.

## Top 5 for Product (Code)

| Theme | Priority € | Code share | Savings € (base) | Flag |
|---|---:|---:|---:|---|
| E-invoice (XRechnung/ZUGFeRD) is rejected | €16,490 | 69% | €12,951 |  |
| Invoice data read wrongly (amount, VAT, date) | €13,926 | 82% | €10,009 |  |
| SAP connector sync errors | €10,803 | 57% | €9,894 |  |
| Duplicate invoice not detected, or wrongly flagged | €8,826 | 74% | €6,708 |  |
| New approval rules editor is confusing | €3,794 | 16% | €8,883 | Coach now, Code later |

## Top 5 for Enablement (Coach)

| Theme | Priority € | Coach share | Savings € (base) | Flag |
|---|---:|---:|---:|---|
| Invoice blocked in matching | €28,999 | 86% | €12,521 |  |
| New approval rules editor is confusing | €18,971 | 81% | €8,883 | Coach now, Code later |
| Approval stuck, approver is away | €18,443 | 87% | €7,563 |  |
| How to create a request for something not in the catalogue | €8,626 | 75% | €4,324 |  |
| User can't see or approve invoices they should have access to | €7,331 | 79% | €3,976 |  |

*Priority € = the theme's yearly cost of the problem × the share of its tickets that this team can prevent.*

## All themes

| Theme | Tickets | Cost of the problem | Product share | Enablement share | Flag |
|---|---:|---:|---:|---:|---|
| Invoice blocked in matching | 130 | €33,877 | 8% | 86% |  |
| E-invoice (XRechnung/ZUGFeRD) is rejected | 120 | €23,910 | 69% | 21% |  |
| New approval rules editor is confusing | 90 | €23,307 | 16% | 81% | Coach now, Code later |
| Approval stuck, approver is away | 80 | €21,155 | 8% | 87% |  |
| SAP connector sync errors | 60 | €18,906 | 57% | 32% |  |
| Invoice data read wrongly (amount, VAT, date) | 70 | €16,965 | 82% | 12% |  |
| Duplicate invoice not detected, or wrongly flagged | 40 | €11,978 | 74% | 21% |  |
| How to create a request for something not in the catalogue | 50 | €11,501 | 17% | 75% |  |
| Supplier asks when they will be paid | 40 | €10,699 | 5% | 58% |  |
| User can't see or approve invoices they should have access to | 50 | €9,312 | 13% | 79% |  |
| Request goes to the wrong approver | 45 | €8,379 | 9% | 86% |  |
| Booking export to DATEV is rejected | 55 | €7,088 | 27% | 58% |  |
| Licence, user seat or billing questions | 60 | €4,850 | 0% | 3% |  |
| Supplier's bank details change is on hold | 35 | €4,388 | 9% | 79% |  |
| Supplier can't log in to the portal | 75 | €2,757 | 11% | 78% |  |

**Coach now, Code later:** a help article exists, most tickets are Coach users, and satisfaction is clearly below average. Teach users now, and give Product the evidence for a redesign.
