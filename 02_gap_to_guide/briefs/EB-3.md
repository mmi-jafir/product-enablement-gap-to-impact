---
brief_id: EB-3
version: v1.1
status: done
outputs: article, bot_answer
content_ids: article=C026
---

*Approved 9 Dec 2026 (test run in the chat). Run again only with force_brief. Copied from `01_code_or_coach/backlog/enablement_briefs.md` (v1.1); that file stays the source for the numbers.*

## EB-3 · Approval stuck, approver away

**Enablement priority 3** · €18,443 a year · **the biggest knowledge-base gap**

**The gap in one line:** there's no help article on what to do when an approver is away, so the bot can't help. Yet the product already has the answer: substitutes and reassignment.

| Evidence | |
|---|---|
| Causes | 64 of 80 caused by users not knowing how (80%) |
| Bot | solves only 6% of chats; **couldn't answer in 49 of 80 tickets**, half of all "bot couldn't answer" cases |
| Timing | peaks in July (13) and August (10), with a second rise in November and December |
| Satisfaction | 3.24, 0.26 below average |

**Who struggles:** requesters (all 80 tickets), but the fix involves approvers (set a substitute) and finance admins (reassign).

**What's missing:** an article at all. The feature works: approvers set a substitute under *Profile > Out of office*, and finance admins can *Reassign* a single pending approval (both in `product_facts.md`). Requesters can also send a reminder to the current approver after 2 working days (C015).

**Open point:** the product facts don't say whether the substitute needs approval rights for the same cost centres. The Module 2 agent must flag this rather than guess.

**Content to create (Module 2 agent, English and German)**
1. **Help article:** "Approver on holiday? Set a substitute, or ask for a reassignment", with a section for each role.
2. **Bot answer** for the questions "my approver is away" and "my request is stuck".
3. **Seasonal reminder** to approvers before summer and Christmas: set a substitute. This uses Module 3's weekly nudges in n8n and is built there, not by the Module 2 agent.

**Success metrics (Module 3)** · Publish before the summer peak.

| Metric | Baseline Apr–Jun 2025 | Proposed target Apr–Jun 2026 |
|---|---:|---:|
| Tickets on this theme | 16 | −40% |
| Bot resolution rate | 20% | 60% |
| "Bot couldn't answer" | 7 | ≤ 1 |
