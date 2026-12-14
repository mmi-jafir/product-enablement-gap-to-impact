# Sources found by the search step (EB-1)

*Test run in the chat: the search was done by hand over the files available in this chat, using the plan's search terms.*

## product_facts (Invoice Matching)
- Matching types: two-way (invoice vs order) or three-way (invoice vs order vs goods receipt), set per client. (C003)
- Default tolerances: Price: 2% per line, at most €100 per line. Quantity: exact. Rounding: €5 on the total. Finance admins change them under **Settings > Matching > Tolerances**. (C003)
- Block reasons: price difference, quantity difference, missing goods receipt, no order found. (C003)
- Releasing: users with the permission *Release blocked invoices* (usually AP clerks) can release with a reason. Missing goods receipts are re-checked automatically when the receipt is posted. (C003)

## product_facts (Roles and permissions)
- Roles: Requester, Approver, AP clerk, Finance admin. (C012)
- Scope: each role applies to selected legal entities and cost centres. Missing access is usually a missing scope. Finance admins edit it under **Settings > Users > [user] > Roles and scope**. (C012)

## C003 (Why an invoice is blocked in matching)
- Block reasons and what to do: price difference → ask the supplier for a credit note, or release with a reason; quantity difference → check the delivery, ask for a corrected invoice; missing goods receipt → ask the requester to confirm receipt, the invoice is checked again automatically; no order found → add the correct order number in the invoice.
- Releasing: click **Release** and enter a reason; the reason is saved for audit purposes.
- Before contacting support, check the block reason. Most blocks are solved by a goods receipt, a credit note or a release.
- If tolerances seem too strict, ask your finance admin to review them.

## support_policy (Matching blocks: when to escalate)
- Escalate only if: (1) the difference is within the client's tolerances but the invoice is still blocked; (2) block reason *Missing goods receipt*, a goods receipt has been posted, and the invoice is still blocked after the automatic re-check; (3) the user has *Release blocked invoices* but **Release** fails or is missing.
- Otherwise resolve with C003. Before escalating, record the block reason, the client's tolerances (**Settings > Matching > Tolerances**) and the invoice ID.

## Not found in any source
- Whether *Release blocked invoices* can be given on its own, or only with the AP clerk role.
- German names for C003's menu paths, buttons and block reasons, and for **Settings > Users > [user] > Roles and scope** (needed for step 5).
