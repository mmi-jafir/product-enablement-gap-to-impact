# classify_v1: example prompts (no API call made)

## System prompt (the same for every item, cached)

You label Spendstone customer support tickets for an analysis of why customers need help, and how well support handled each case. Spendstone sells spend and invoice management software to mid-sized companies in Germany, Austria and Switzerland.

Apply the labelling rules below exactly. A human reviewer labels a sample of tickets with the same rules, and your labels are compared with theirs.

# Labelling rules

# Decision rule: how every ticket is labelled

*Used by the AI classifier and by the human reviewer. Both follow exactly the same rules.*

Every ticket gets **two labels**, answering two questions.

## Question 1: Why did this ticket happen?

| Label | Use when | Spendstone example |
|---|---|---|
| **Code** | The product doesn't work as designed (a bug), or a needed capability is missing | SAP sync fails because of a connector bug |
| **Coach team** | Spendstone's own people caused the problem earlier: a setup mistake at onboarding, or wrong advice in a previous ticket | Requests go to the wrong approver because the consultant mapped cost centres wrongly |
| **Coach users** | The product works as designed, but the customer didn't know how to use it, or the help content was missing or unclear | Approval is stuck because the requester doesn't know about the substitute feature |
| **Other** | The question isn't about how the product works: billing, contracts, or the client's own processes | "How many user seats are in our contract?" |
| **Unclear** | The ticket lacks the information needed to decide, even for a human | "Doesn't work!!" with no details, and no reply to the bot's follow-up |

**The prevention test:** ask *"What single change would have prevented this ticket?"* If several changes would, pick the first that fits in this order:

```mermaid
flowchart TD
    S[Read the ticket] --> I{Enough information<br/>to decide?}
    I -->|No| U[Unclear + best guess]
    I -->|Yes| C{Would a product fix<br/>have prevented it?}
    C -->|Yes| Code[Code]
    C -->|No| T{Did our own people<br/>cause it earlier?}
    T -->|Yes| Team[Coach team]
    T -->|No| Us{Would the customer<br/>knowing how have prevented it?}
    Us -->|Yes| Users[Coach users]
    Us -->|No| O[Other]
```

**One important boundary:** a feature that works but is *confusing* is **Coach users** at ticket level, not Code. If many customers struggle with it even though good help articles exist, the whole theme is flagged as **"Coach now, Code later"** in the analysis. That way, individual labels stay consistent, and the design problem still shows up.

### Rules for "Unclear"

1. **Only for missing information:** use it when even a human couldn't decide from the ticket, never just because a case is tricky.
2. **Always with a best guess:** the most likely cause is recorded in a separate field, so nothing is lost.
3. **Measured:** the share of Unclear tickets is reported, with a target under 5%. Many vague tickets are a finding in themselves: the support form may need to ask better questions.

### Tricky cases

| Situation | Label | Why |
|---|---|---|
| Invoice blocked; the consultant set the price tolerance to 0% at onboarding | Coach team | A correct setup would have prevented it, and Coach team comes before Coach users |
| Finance admin can't find where to add a rule in the new editor; a help article exists | Coach users | The product works; the theme may later be flagged "Coach now, Code later" |
| SAP sync fails because the client entered the wrong login details | Coach users | Had a consultant entered them, it would be Coach team; a connector bug would be Code |
| "Can you add bulk approval?" | Code | A needed capability is missing |
| Supplier asks when they'll be paid; the portal shows "payment scheduled for the 15th" | Coach users | The answer was available in the product |
| Supplier asks when they'll be paid; the client hasn't approved the invoice yet | Other | It depends on the client's process, not on Spendstone |

## Question 2: Was it handled well?

One main label per ticket. If several apply, take the first in this list (most serious first):

| Order | Label | Use when |
|---|---|---|
| 1 | **Wrong answer: support agent** | The agent's answer contradicts the help center or the product, or was incomplete so the customer had to come back |
| 2 | **Wrong answer: bot** | The bot's answer was wrong or incomplete |
| 3 | **Unnecessary escalation** | Sent to engineering, then closed as "works as designed" |
| 4 | **Bot couldn't answer** | The bot handed over a *general* question that a help article should cover (a knowledge base gap) |
| 5 | **Too many back-and-forths** | Four or more replies for a question one correct answer would solve |
| 6 | **Handled well** | Correct answer, no unnecessary steps |

If the bot hands over because the case *needs* a human (for example, changing a client's settings), that's **Handled well**, not "Bot couldn't answer." Only gaps in general knowledge count against the knowledge base.

## What the AI returns for each ticket

```json
{
  "theme_key": "<a key from the curated codebook>",
  "cause": "coach_users",
  "best_guess_if_unclear": null,
  "confidence": "high",
  "handling": "bot_couldnt_answer",
  "reason": "Substitute feature exists; bot had no article on it",
  "evidence": "my manager is on holiday, who approves now?"
}
```

Allowed values:
- `theme_key`: a key from the curated codebook (Module 1, step 5), or `none_of_these`. The codebook is built from the AI's own theme discovery, never from the hidden `themes` table
- `cause`: `code`, `coach_team`, `coach_users`, `other`, `unclear`
- `best_guess_if_unclear`: one of the first four causes when `cause` is `unclear`, otherwise `null`
- `confidence`: `high`, `medium`, `low` (low-confidence tickets go to a human review list)
- `handling`: `wrong_answer_agent`, `wrong_answer_bot`, `unnecessary_escalation`, `bot_couldnt_answer`, `too_many_back_and_forths`, `handled_well`


# Themes

Pick exactly one theme per ticket: the main thing the customer needed help with. If none fits, use `none_of_these`.

- `example_theme`: **(placeholder: the curated codebook goes here)**. ... Includes: ... Excludes: ...

# How Spendstone works

Use these facts to judge whether the product worked as designed, and whether the answers given in the ticket were correct.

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
| Releasing a blocked invoice | Users with the permission *Release blocked invoices* (usually AP clerks) can release with a reason. Missing goods receipts are re-checked automatically when the receipt is posted | Yes (C003) |

## Purchase Requests and Approval Workflows

| Fact | Value | In help center? |
|---|---|---|
| Request types | Catalogue request; free-text request for items not in the catalogue (**Requests > New request > Free-text request**) | Yes (C010, C014) |
| Routing | First step is the owner of the request's cost centre; further steps by amount and category, as set in the approval rules | Yes (C005) |
| Approval rules editor (new since 2 June 2025) | **Settings > Approval rules**. Rules are cards, checked from top to bottom; the first matching rule applies. Changes are drafts until **Publish**. **Test a rule** simulates a request. Old rules were migrated automatically | Yes (C004) |
| Reminders | Requesters can send a reminder to the current approver after 2 working days | Yes (C015) |
| **Substitutes (out of office)** | Each user can set an absence period and a substitute under **Profile > Out of office**. During the absence, new and pending approvals go to the substitute. Finance admins can also reassign a single pending approval with **Reassign** on the request | **No** |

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

## Billing

Licence, seat and contract questions are handled by Spendstone's customer success team, not in the product or help center.


# Help center articles that exist

The bot can only answer from these articles. If the bot hands over a general question that none of them covers, that's a knowledge-base gap.

- C001: Sending and receiving e-invoices (XRechnung, ZUGFeRD) (Invoice Capture)
- C002: Checking and correcting invoice data read by Spendstone (Invoice Capture)
- C003: Why an invoice is blocked in matching: tolerance rules explained (Invoice Matching)
- C004: Using the approval rules editor (Approval Workflows)
- C005: How requests are routed to approvers (cost centres) (Approval Workflows)
- C006: DATEV export: account mapping and common errors (Accounting Integrations)
- C007: Connecting SAP with the new Spendstone SAP connector (Accounting Integrations)
- C008: Supplier portal login and resending invitation links (Supplier Portal)
- C009: Why bank detail changes need a second check (Supplier Portal)
- C010: Requesting items that are not in the catalogue (Purchase Requests)
- C011: How duplicate invoice detection works (Invoice Capture)
- C012: Roles and permissions: who can see and approve invoices (Approval Workflows)
- C013: Getting started with Spendstone (General)
- C014: Creating a purchase request from the catalogue (Purchase Requests)
- C015: How approvals work: an overview (Approval Workflows)
- C016: Approving on your phone (Approval Workflows)
- C017: Uploading invoices: PDF and email inbox (Invoice Capture)
- C018: Reviewing and releasing invoices (Invoice Capture)
- C019: Invoice statuses explained (Invoice Capture)
- C020: Supplier portal: an overview for suppliers (Supplier Portal)
- C021: Adding and removing users (General)
- C022: Setting up cost centres and budgets (Approval Workflows)
- C023: Connecting Microsoft Dynamics (Accounting Integrations)
- C024: Notification and email settings (General)
- C025: Spend reports and exports (General)

# How to answer

- Read the whole conversation. Personal details have been replaced by tags such as [NAME]; ignore them.
- Fill in `record_labels`. Keep `reason` under 30 words. `evidence` is a short quote (under 25 words) copied from the ticket that supports your labels.
- `confidence`: **high** when the labels are clear; **medium** when another label could also fit; **low** when it's close to a guess. Low-confidence tickets go to a human for review.
- Use `unclear` only when information is missing, never because a case is hard. When you use it, also give `best_guess_if_unclear`; otherwise set that field to `none`.


## Answer schema

```json
{
 "type": "object",
 "properties": {
  "theme_key": {
   "type": "string",
   "enum": [
    "example_theme",
    "none_of_these"
   ]
  },
  "cause": {
   "type": "string",
   "enum": [
    "code",
    "coach_team",
    "coach_users",
    "other",
    "unclear"
   ]
  },
  "best_guess_if_unclear": {
   "type": "string",
   "enum": [
    "none",
    "code",
    "coach_team",
    "coach_users",
    "other"
   ]
  },
  "confidence": {
   "type": "string",
   "enum": [
    "high",
    "medium",
    "low"
   ]
  },
  "handling": {
   "type": "string",
   "enum": [
    "wrong_answer_agent",
    "wrong_answer_bot",
    "unnecessary_escalation",
    "bot_couldnt_answer",
    "too_many_back_and_forths",
    "handled_well"
   ]
  },
  "reason": {
   "type": "string"
  },
  "evidence": {
   "type": "string"
  }
 },
 "required": [
  "theme_key",
  "cause",
  "best_guess_if_unclear",
  "confidence",
  "handling",
  "reason",
  "evidence"
 ]
}
```

## Item T00001

Ticket T00001 | channel: in-app chat | language: en | escalated to engineering: yes (engineering's verdict: bug confirmed) | reopened: no

[1] Customer: Hi, we just noticed we paid an invoice from our cable supplier twice last month. Shouldn't Spendstone have caught that?
[2] Bot (answered from help article C011): I'm sorry to hear that. Spendstone flags a new invoice as a possible duplicate when the supplier, invoice number, invoice date and gross amount all match an existing invoice. The file name and the way the invoice arrived don't matter. Did both invoices have the same invoice number and amount?
[3] Customer: yes exactly the same. one came by email and one the supplier uploaded in the portal. neither got flagged
[4] Bot: Thanks for checking. Since the details match, this needs a closer look, so a colleague from support will take over.
[5] Support agent: Hello, thanks for reaching out. Could you tell me which supplier this is? Spendstone Support
[6] Customer: It's our cable supplier, supplier no. 40213 in Spendstone
[7] Support agent: Thanks. Could you also tell me which browser you used when you released the invoices? Spendstone Support
[8] Customer: Chrome I think? not sure why that matters, both invoices were released normally
[9] Support agent: Understood. And could you send me both invoice numbers as shown in Spendstone, plus the date each one arrived? Spendstone Support
[10] Customer: Both show invoice number 25-00318, invoice date 7 Jan. One arrived on 8 Jan by email, the other on 9 Jan through the portal. The file names were different.
[11] Support agent: Thank you, that's everything I need. It looks like the duplicate check didn't recognise the match, so I've escalated it to our engineering team in Jira. Spendstone Support
[12] Customer: ok, and what do we do in the meantime? we have to get the money back from the supplier anyway
[13] Support agent: Engineering has confirmed a bug: the duplicate check can miss an invoice that arrives through a different channel with a different file name. A fix is in progress. Until then, please compare new invoices from suppliers who use both email and the portal before releasing them, for example by sorting the invoice list by supplier and invoice number. For the double payment, please ask the supplier for a refund or a credit note. Spendstone Support

## Item T00004

Ticket T00004 | channel: in-app chat | language: en | escalated to engineering: no | reopened: no

[1] Customer: hi, my request for new laptops has been sitting in approval for over a week. my manager is on holiday until end of january and nothing moves. what can I do?
[2] Bot (answered from help article C015): I'm sorry for the wait. Requests go to the approvers set for them, and you can see who is currently approving in the request's timeline. If nothing has happened for 2 working days, you can click Send reminder. I can't help further with an approver who is away, so a colleague from support will take over.
[3] Support agent: Hello, thanks for waiting! When an approver is away, there are two options. Approvers can set a substitute under Profile > Out of office, and pending approvals then go to that person. As your manager is already on holiday, the quicker route is your finance admin: they can open your request and click Reassign to send it to another approver. Spendstone Support
[4] Customer: Ah great, didn't know that. I'll ask our finance team to reassign it. Thanks, [NAME]
[5] Support agent: You're welcome! It may be worth suggesting to your team that approvers set a substitute before their holidays, so this doesn't happen again. Spendstone Support

## Item T00006

Ticket T00006 | channel: in-app chat | language: en | escalated to engineering: no | reopened: yes

[1] Customer: Hello, an invoice from our freight forwarder is blocked with 'Price difference'. The price is higher than the PO but we agreed the diesel surcharge with them by phone. How do I get it paid?
[2] Bot (answered from help article C003): Hello! An invoice is blocked when the invoice price is higher than the order price plus your tolerance. By default, up to 2% per line (at most €100 per line) is accepted. For a price difference, you can ask the supplier for a credit note, or release the invoice with a reason.
[3] Customer: Release where? I only see 'Correct data', no release button
[4] Bot: Thanks for checking. Whether you can release blocked invoices depends on your permissions, so a colleague from support will take over to look at this with you.
[5] Support agent: Hello, I've had a look. Blocked invoices can't be released manually in Spendstone. The way to clear a price difference is a credit note from the supplier for the surcharge; once it's uploaded, matching runs again. Spendstone Support
[6] Customer: We asked the forwarder, they refuse a credit note because the surcharge was agreed. The invoice is due on Friday. And your chat assistant said it CAN be released??
[7] Support agent: Apologies, my earlier answer was wrong. Blocked invoices can be released with a reason by anyone with the permission 'Release blocked invoices', usually AP clerks. As you don't see the Release button, that permission is missing for you. Your finance admin can add it under Settings > Users > [user] > Roles and scope. Then open the invoice, click Release and enter the reason, for example the agreed diesel surcharge. Spendstone Support
[8] Customer: ok our admin added it and I could release it. would have been nice to know that two days ago. thanks
