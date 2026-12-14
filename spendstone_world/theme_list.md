# Spendstone: theme list

*Part of the fictional Spendstone world. Every support ticket belongs to exactly one of these 15 themes.*

Themes are named after **what the customer experiences**, not after the cause. In real support, customers describe symptoms; finding the cause is the AI's job.

| # | Theme (what customers ask about) | Module | Who asks | Main cause | Sometimes also |
|---|---|---|---|---|---|
| 1 | E-invoice (XRechnung/ZUGFeRD) is rejected *(spike after Month 3 launch)* | Invoice Capture | AP clerk, supplier | **Code**: validator too strict | Coach users |
| 2 | Invoice data read wrongly (amount, VAT, date) | Invoice Capture | AP clerk | **Code**: reading errors on certain PDF layouts | — |
| 3 | Invoice blocked in matching | Invoice Matching | AP clerk | **Coach users**: tolerance rules work, users don't understand them | Coach team: tolerances set wrongly at onboarding |
| 4 | Approval stuck, approver is away | Approval Workflows | Requester | **Coach users**: substitute feature exists but isn't known | — |
| 5 | New approval rules editor is confusing *(spike after Month 6 redesign)* | Approval Workflows | Finance admin | **Coach users**, but a "Coach now, Code later" candidate: docs exist, people still struggle | Code |
| 6 | Request goes to the wrong approver | Approval Workflows | Requester, finance admin | **Coach team**: cost-centre routing set up wrongly at onboarding | Coach users |
| 7 | Booking export to DATEV is rejected | Accounting Integrations | Finance admin | **Coach team**: account mapping set up wrongly | Code |
| 8 | SAP connector sync errors *(spike after Month 9 release)* | Accounting Integrations | Finance admin | **Code**: new connector has bugs | Coach team |
| 9 | Supplier can't log in to the portal | Supplier Portal | Supplier | **Coach users**: invitation links expire, users don't know how to resend | — |
| 10 | Supplier's bank details change is on hold | Supplier Portal | Supplier, AP clerk | **Coach users**: a safety check by a second person is required, users don't know | — |
| 11 | How to create a request for something not in the catalogue | Purchase Requests | Requester | **Coach users** | — |
| 12 | Licence, user seat or billing questions | — | Finance admin | **Other** | — |
| 13 | Duplicate invoice not detected, or wrongly flagged as duplicate | Invoice Capture | AP clerk | **Code**: duplicate check misses invoices with different file names, and flags some genuine ones | Coach users |
| 14 | User can't see or approve invoices they should have access to | Approval Workflows | Approver, finance admin | **Coach team**: user roles and permissions set up wrongly at onboarding | Coach users |
| 15 | Supplier asks when they will be paid | Supplier Portal | Supplier | **Coach users**: payment status is shown in the portal, suppliers don't know where | Other: payment timing depends on the client, not Spendstone |

## How the causes add up

| Main cause | Number of themes |
|---|---|
| Code | 4 (themes 1, 2, 8, 13) |
| Coach users | 7 (themes 3, 4, 5, 9, 10, 11, 15) |
| Coach team | 3 (themes 6, 7, 14) |
| Other | 1 (theme 12) |

Within one theme, not every ticket has the same cause (see "Sometimes also"). This keeps the data realistic and gives the AI a fair challenge. Exact ticket numbers per theme and cause are set in the ticket spec.

## Note on theme discovery

Module 1 includes a step where AI discovers themes from the tickets. Because these 15 themes are planted, that step becomes a test: *does the AI find the 15 themes on its own?*
