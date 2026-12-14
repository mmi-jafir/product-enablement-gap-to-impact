# Spendstone: product facts (internal reference)

*How Spendstone is **designed** to work. The help articles, the ticket writer (step 4) and the Module 2 agent all follow these facts, so the fictional product behaves the same everywhere.*

*This file describes intended behaviour only. It contains no known bugs, no causes and no ticket themes, so it may be given to the classifier as product context (the way a real support team has internal product notes). Known bugs live only in the ticket spec and the answer key.*

## Invoice Capture

| Fact | Value | In help center? |
|---|---|---|
| Ways to receive invoices | Upload (**Invoices > Upload**), the client's invoice inbox email address (shown under **Settings > Invoice inbox**), supplier portal | Yes (C017) |
| File rules | PDF, JPG, PNG or XML; max 20 MB; one invoice per file | Yes (C017) |
| Fields read from PDFs | Supplier, invoice number, invoice date, due date, net amount, VAT rate and amount, gross amount, order number. Unsure fields are highlighted yellow | Yes (C002) |
| E-invoice formats | XRechnung 3.0 (UBL or CII); ZUGFeRD 2.x / Factur-X profiles EN 16931, EXTENDED, XRECHNUNG. MINIMUM and BASIC WL are processed as plain PDFs | Yes (C001) |
| E-invoice check | Each e-invoice is checked against the official rules of its format; failures get status *Rejected* with the reason and the failed rule | Yes (C001) |
| Duplicate check | Compares supplier, invoice number, invoice date and gross amount. File name plays no role. Matches are flagged *Possible duplicate*; an AP clerk confirms or dismisses | Yes (C011) |

## Invoice Matching

| Fact | Value | In help center? |
|---|---|---|
| Matching types | Two-way (invoice vs order) or three-way (invoice vs order vs goods receipt), set per client | Yes (C003) |
| Default tolerances | Price: 2% per line, at most €100 per line. Quantity: exact. Rounding: €5 on the total. Finance admins change them under **Settings > Matching > Tolerances** | Yes (C003) |
| Block reasons | Price difference, quantity difference, missing goods receipt, no order found | Yes (C003) |
| Releasing a blocked invoice | Users with the permission *Release blocked invoices* (usually AP clerks) can release with a reason. Finance admins can give the permission on its own under Roles and scope, without the AP clerk role (added 9 Dec 2026, Module 2 approval of C027). Missing goods receipts are re-checked automatically when the receipt is posted | Yes (C003) |

## Purchase Requests and Approval Workflows

| Fact | Value | In help center? |
|---|---|---|
| Request types | Catalogue request; free-text request for items not in the catalogue (**Requests > New request > Free-text request**) | Yes (C010, C014) |
| Routing | First step is the owner of the request's cost centre; further steps by amount and category, as set in the approval rules | Yes (C005) |
| Approval rules editor (new since 2 June 2025) | **Settings > Approval rules**. Rules are cards, checked from top to bottom; the first matching rule applies. Changes are drafts until **Publish**. **Test a rule** simulates a request. Old rules were migrated automatically | Yes (C004) |
| Reminders | Requesters can send a reminder to the current approver after 2 working days | Yes (C015) |
| **Substitutes (out of office)** | Each user can set an absence period and a substitute under **Profile > Out of office**. During the absence, new and pending approvals go to the substitute. Finance admins can also reassign a single pending approval with **Reassign** on the request. The substitute must have the Approver role for the same cost centres (added 9 Dec 2026, Module 2 approval of C026) | Yes (C026, published 2 Mar 2026) |

## Roles and permissions

| Fact | Value | In help center? |
|---|---|---|
| Roles | Requester, Approver, AP clerk, Finance admin | Yes (C012) |
| Scope | Each role applies to selected legal entities and cost centres. Missing access is usually a missing scope. Finance admins edit it under **Settings > Users > [user] > Roles and scope** | Yes (C012) |

## Supplier Portal

| Fact | Value | In help center? |
|---|---|---|
| Invitations | Sent by the client's AP team; links are valid for 7 days. Expired: **Request a new invitation** on the login page, or ask the client contact to resend | Yes (C008) |
| Sign-in | Email and password, plus a 6-digit code sent by email. Password reset links are valid for 1 hour | Yes (C008) |
| Bank details changes | **Company > Bank details**. A change stays *Pending verification* until a second person at the client confirms it, usually after calling the supplier on a known number (typically within 2 working days). Payments go to the old account until then | Yes (C009) |
| **Payment status** | **Invoices** list in the portal, column **Payment**: Received, In approval, Approved, Payment scheduled (with date), Paid. The date depends on the client's approval and payment terms, not on Spendstone | **No** |

## Accounting Integrations

| Fact | Value | In help center? |
|---|---|---|
| DATEV | Booking batch export. Mapping of expense categories to G/L accounts (SKR03 or SKR04), tax keys, cost centres (KOST1) and supplier accounts under **Settings > Integrations > DATEV > Mapping**. G/L account length must match the client's DATEV setting | Yes (C006) |
| SAP connector (new since 1 September 2025) | Connects to SAP S/4HANA and ECC with a technical user. Settings: system URL, SAP client, credentials, company code mapping. Syncs every 15 minutes; errors in **Sync log**. Existing SAP clients move from the old file interface with an implementation consultant | Yes (C007) |
| Microsoft Dynamics | Dynamics 365 Business Central; sign in with a Microsoft admin account, choose the company, map accounts, tax groups and vendors. Syncs every 15 minutes | Yes (C023) |

## German menu names

The German help center translates menu paths and buttons (for example **Settings > Approval rules** is **Einstellungen > Freigaberegeln**). For features that already have a German article, that article's wording applies. For features without an article yet, these names apply:

| English | German | Added |
|---|---|---|
| **Profile > Out of office** | **Profil > Abwesenheit** | 9 Dec 2026 (Module 2, EB-3) |
| substitute | Vertretung | 9 Dec 2026 (Module 2, EB-3) |
| **Reassign** | **Neu zuweisen** | 9 Dec 2026 (Module 2, EB-3) |

## Billing

Licence, seat and contract questions are handled by Spendstone's customer success team, not in the product or help center.
