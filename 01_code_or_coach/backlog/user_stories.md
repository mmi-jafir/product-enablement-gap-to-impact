# User stories for Product

*Draft v1 · drafted with Claude from [`evidence_packs.md`](evidence_packs.md), reviewed by the analyst.*
*Data: answer key ("perfect classifier" view). Numbers are refreshed once the AI labels exist.*

These are the themes where a **product change** would prevent most tickets: the "Code" side of Code or Coach. They are ordered by Product priority from the [business case](../deliverables/business_case_summary.md) (yearly cost of the problem × share of tickets caused by Code).

Each story describes the **problem and the outcome**, not the solution. Engineering decides how. Where the tickets will tell us more once their text exists (for example, *which* rule fails most often), that is marked **To confirm from ticket text**.

---

## US-1 · Valid e-invoices are rejected

**Priority 1** · Product value €16,490 a year · 120 tickets since the launch on 3 March 2025

> As a **supplier** sending an XRechnung or ZUGFeRD invoice to a Spendstone customer,
> I want **e-invoices that meet the official rules to be accepted**,
> so that **I get paid on time and don't have to resend or switch to PDF**.

| Evidence | |
|---|---|
| Tickets | 120 in ten months; 80 caused by Code (67%); peak in the launch month |
| Who asks | Suppliers 70%, AP clerks 30%; 35% in German (twice the average) |
| Engineering | 51 escalations, all confirmed as bugs |
| Baseline Apr–Jun 2025 | 50 tickets |

**Acceptance criteria**
- Given an XRechnung 3.0 file (UBL or CII) or a ZUGFeRD 2.x file with profile EN 16931, EXTENDED or XRECHNUNG that passes the official validation, when it arrives, then Spendstone accepts it.
- Given a file that is rejected, then the message names the failed rule and how to fix it, in the user's language (German or English).
- A regression set of valid sample files for every supported syntax and profile passes before each release.

**To confirm from ticket text:** which validation rules account for most wrongful rejections (top 3), from the classifier's evidence quotes.

---

## US-2 · Invoice data is read wrongly

**Priority 2** · €13,926 a year · 70 tickets, steady all year

> As an **AP clerk**,
> I want **amounts, VAT and dates to be read correctly from supplier PDFs**,
> so that **I don't correct fields by hand or risk posting a wrong amount**.

| Evidence | |
|---|---|
| Tickets | 70; 55 caused by Code (79%); all from AP clerks |
| Engineering | 27 escalations, all confirmed as bugs |
| Bot | solves 52% of chats on its own; for a product fault that can only be a workaround |
| Baseline Apr–Jun 2025 | 23 tickets |

**Acceptance criteria**
- A test set of invoice layouts covers the number and date formats used in Germany, Austria and Switzerland, and multi-rate VAT tables.
- Fields Spendstone is unsure about are highlighted, never silently filled with a wrong value.
- Examples sent through *Report a reading error* are added to the test set.

**To confirm from ticket text:** which layouts or formats cause most errors.

---

## US-3 · SAP connector sync errors

**Priority 3** · €10,803 a year · 60 tickets in the four months since the release on 1 September 2025

> As a **finance admin at a company using SAP**,
> I want **the new connector to post every invoice exactly once, or tell me clearly what to fix**,
> so that **our books are complete and I don't need support to read the sync log**.

| Evidence | |
|---|---|
| Tickets | 60 (all SAP clients); 32 caused by Code, 18 by setup during onboarding or migration |
| Satisfaction | 3.10, 0.4 below average |
| Engineering | 17 escalations, all confirmed as bugs |
| Run rate | 15 tickets a month since September, the most of any theme (next: matching, 11) |

**Acceptance criteria**
- On the SAP test landscapes (S/4HANA and ECC), a full month of invoices syncs with every record posted exactly once, or shown in the Sync log with an actionable message.
- A retry never creates a second posting.
- Every error message in the Sync log links to the matching help-article section.

**Linked:** the 18 setup errors are an Enablement topic for implementation consultants ([EB-T2](enablement_briefs.md#eb-t2)).

---

## US-4 · Duplicate invoices are missed, or genuine ones flagged

**Priority 4** · €8,826 a year · 40 tickets

> As an **AP clerk**,
> I want **the same invoice to be caught whichever way it arrives, and genuine invoices not to be blocked**,
> so that **we never pay twice, and I don't waste time dismissing false alarms**.

| Evidence | |
|---|---|
| Tickets | 40; 28 caused by Code (70%) |
| Engineering | 15 escalations, all confirmed as bugs |
| Bot | 6 wrong answers |

**Acceptance criteria**
- Given the same supplier, invoice number, invoice date and gross amount, when a second copy arrives by any channel (upload, email or portal) under any file name, then it is flagged as a possible duplicate.
- Given two invoices from different suppliers with the same invoice number, then neither is flagged.

---

## US-5 · Approval rules editor: collect the evidence for a redesign

**"Coach now, Code later"** · €3,794 of Product value now, €18,971 of Enablement value · 90 tickets since the redesign on 2 June 2025

> As a **finance admin**,
> I want **the editor to make clear which rule applies, whether my change is live, and who will approve**,
> so that **I can change our approval rules without contacting support**.

| Evidence | |
|---|---|
| Tickets | 90 in seven months; 70 caused by users not knowing how (78%), although a help article exists |
| Satisfaction | 3.11, 0.39 below average |
| Bot | solves 64% of chats, yet tickets keep coming |
| Bugs | 14 tickets caused by Code (13 confirmed): triage separately |

**Why "Code later":** the product works and is documented, yet admins keep struggling. Enablement acts first ([EB-2](enablement_briefs.md#eb-2)). If tickets stay high after the new guidance, that's the evidence for a redesign.

**Acceptance criteria (for the redesign, if needed)**
- In a usability test with 5 finance admins, all complete three typical tasks without help: add a rule that applies, change rule order, publish a change.
- Ticket volume on this theme falls by at least half compared with the quarter after Enablement's fix.

**To confirm from ticket text:** the top three confusion points, ranked.

---

## Smaller Code items (triage with engineering)

Code-caused tickets in themes that are mainly Enablement topics. Too few for a story each; worth a bug-triage session.

| Theme | Code tickets |
|---|---:|
| Booking export to DATEV is rejected | 14 |
| Invoice blocked in matching | 10 |
| Supplier can't log in to the portal | 8 |
| How to create a request for something not in the catalogue | 8 |
| Approval stuck, approver is away | 6 |
| User can't see or approve invoices they should have access to | 6 |
