# Spendstone: support policy (internal)

*Part of the fictional Spendstone world. Rules set by Spendstone's support lead for how support agents work. In this portfolio the analyst plays the support lead and owns this file.*

*The Module 2 agent may cite this file like any other source. It is **not** given to the Module 1 classifier, and it contains no known bugs, causes or ticket themes. Product behaviour is defined in [`product_facts.md`](product_facts.md); this file only says what support agents should do.*

## Matching blocks: when to escalate to engineering

Escalate a blocked invoice to engineering **only if one of these is true:**

1. The difference is **within** the client's tolerances, but the invoice is still blocked.
2. The block reason is *Missing goods receipt*, a goods receipt has been posted, and the invoice is still blocked after the automatic re-check.
3. A user has the permission *Release blocked invoices*, but **Release** fails or is missing.

In every other case, resolve the ticket with the "what to do" steps in help article C003.

**Before escalating,** record in the ticket: the block reason shown, the client's tolerances (**Settings > Matching > Tolerances**) and the invoice ID.

**Why these three:** each one describes the product not behaving as `product_facts.md` says it should. Anything else is the matching check working as designed.
