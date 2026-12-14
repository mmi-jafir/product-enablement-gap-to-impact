=== article ===
---
content_id: C027
language: en
title: "No Release button on a blocked invoice?"
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# No Release button on a blocked invoice?

Only users with the permission *Release blocked invoices*, usually AP clerks, can release a blocked invoice. If you don't see the **Release** button, you don't have this permission. You can get it, but first check whether you need a release at all.

## If you are an AP clerk

1. Check the block reason. Most blocks are solved by a goods receipt, a credit note or a release. "Why an invoice is blocked in matching: tolerance rules explained" shows what to do for each reason.
2. If the invoice does need a release, ask your finance admin for the permission *Release blocked invoices*, or ask a colleague who has it.

When you release an invoice, you enter a reason. The reason is saved for audit purposes.

## If you are a finance admin

Permissions are part of each user's roles and scope. Open **Settings > Users > [user] > Roles and scope**.

[NEEDS INPUT: Can the permission *Release blocked invoices* be given on its own, or only by giving the user the AP clerk role?]

Also check the scope: each role applies to selected legal entities and cost centres, and missing access is usually a missing scope.

## Good to know

- A missing goods receipt needs no release. The invoice is checked again automatically when the receipt is posted.
- If tolerances seem too strict for your business, your finance admin can review them under **Settings > Matching > Tolerances**.

=== bot_answer ===
Only users with the permission *Release blocked invoices*, usually AP clerks, see the **Release** button. If it's missing, ask your finance admin for access, or ask a colleague who has it. First check the block reason, though: many blocks are solved by a goods receipt or a credit note instead. A missing goods receipt needs no release, because the invoice is checked again automatically when the receipt is posted. Full guide: "No Release button on a blocked invoice?".

=== agent_quiz ===
---
content_id: C028
language: en
title: "Quiz: blocked invoices and when to escalate"
type: quiz
audience: support agents
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# Quiz: blocked invoices and when to escalate

## Question 1

An AP clerk writes: "This invoice is blocked with the reason *Missing goods receipt*. Nobody has confirmed the delivery yet." What do you advise?

- A. Escalate to engineering.
- B. Ask the requester to confirm receipt. The invoice is then checked again automatically.
- C. Release the invoice with a reason.
- D. Ask the finance admin to raise the tolerances.

## Question 2

The invoice price is above the order price plus the client's tolerance, and the block reason is *Price difference*. What do you advise?

- A. Escalate to engineering: the check is too strict.
- B. Delete the invoice and upload it again.
- C. Ask the supplier for a credit note, or release the invoice with a reason.
- D. Add the order number in the invoice.

## Question 3

An AP clerk says the **Release** button is missing on a blocked invoice. What is the most likely cause?

- A. A bug in invoice matching.
- B. The user doesn't have the permission *Release blocked invoices*.
- C. The invoice is a possible duplicate.
- D. The tolerances are set too strictly.

## Question 4

Which of these tickets should go to engineering?

- A. The price difference is above the client's tolerance.
- B. The block reason is *Missing goods receipt*, and no receipt has been posted.
- C. The difference is within the client's tolerances, but the invoice is still blocked.
- D. The block reason is *No order found*.

## Question 5

You decide to escalate a matching ticket. What must you record in the ticket first?

- A. The block reason, the client's tolerances and the invoice ID.
- B. Only the invoice ID.
- C. The supplier's name and address.
- D. Nothing: engineering can see everything.

## Answer key

1. **B.** A missing goods receipt is solved by confirming receipt; the invoice is re-checked automatically. Source: C003.
2. **C.** A price difference above tolerance means the check works as designed. Source: C003.
3. **B.** Only users with this permission can release. Escalate only if the user has the permission and the button is still missing. Sources: C003, support policy.
4. **C.** A block within tolerance is the product not behaving as designed. Source: support policy.
5. **A.** These three facts let engineering check the case quickly. Source: support policy.

=== training ===
---
content_id: C029
language: en
title: "Matching: when a block is not a bug"
type: training
audience: support agents
module: Invoice Matching
status: draft
brief: EB-1 v1.1
---

# Matching: when a block is not a bug

## What you will learn

Invoice matching blocks an invoice when it differs from its order (and from the goods receipt, if the client uses three-way matching) by more than the client allows. A blocked invoice is not an error: it means the check is working. After this training you can tell the four block reasons apart, give the right next step for each, and recognise the rare cases that belong with engineering.

## The four block reasons

| Reason shown | What it means | What to advise |
|---|---|---|
| Price difference | The invoice price is above the order price plus tolerance | A credit note from the supplier, or a release with a reason |
| Quantity difference | More was invoiced than ordered or received | Check the delivery; ask for a corrected invoice |
| Missing goods receipt | Nobody has confirmed the delivery yet | The requester confirms receipt; the invoice is checked again automatically |
| No order found | The order number is missing or unknown | Add the correct order number in the invoice |

The default tolerances are 2% per line for price (at most €100 per line), an exact match for quantity, and €5 on the total for rounding. Each client can change them under **Settings > Matching > Tolerances**, so always check the client's own values.

## When to escalate

Escalate to engineering only in these three cases:

1. The difference is within the client's tolerances, but the invoice is still blocked.
2. The reason is *Missing goods receipt*, a receipt has been posted, and the invoice is still blocked after the automatic re-check.
3. The user has the permission *Release blocked invoices*, but **Release** fails or is missing.

Before you escalate, record the block reason, the client's tolerances and the invoice ID.

## Worked example

An AP clerk writes that an invoice is blocked and the **Release** button is missing. First, ask for the block reason. It is *Price difference*, and the difference is above the client's tolerance, so the check is working. Next, the missing button: the clerk doesn't have *Release blocked invoices*. You advise asking the supplier for a credit note, or asking the finance admin for the permission. No escalation is needed.

## Check yourself

Take the quiz "Quiz: blocked invoices and when to escalate". Aim for five out of five before you handle matching tickets alone.
