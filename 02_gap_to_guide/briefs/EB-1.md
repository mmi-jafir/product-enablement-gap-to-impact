---
brief_id: EB-1
version: v1.1
status: done
outputs: article, bot_answer, agent_quiz, training
content_ids: article=C027, agent_quiz=C028, training=C029
---

*Approved 9 Dec 2026 (test run in the chat). Run again only with force_brief. Copied from `01_code_or_coach/backlog/enablement_briefs.md` (v1.1); that file stays the source for the numbers.*

## EB-1 · Invoice blocked in matching

**Enablement priority 1** · €28,999 a year · the largest theme (130 tickets)

**The gap in one line:** AP clerks don't know what to do next with a blocked invoice. New support agents often give the wrong answer and escalate blocks that work exactly as designed.

| Evidence | |
|---|---|
| Causes | 83 users not knowing how (64%), 24 setup errors at onboarding, 10 Code |
| Bot | solves only 27% of chats; 21 times it couldn't answer, **although an article exists** (C003, tolerance rules) |
| Support agents | 23 wrong answers. Agents in their first three months: 50% wrong on this theme vs 15% for others (22 tickets: small sample) |
| Escalations | 30 escalated to engineering and closed as "works as designed": 60% of all unnecessary escalations |
| Satisfaction | 3.27, 0.23 below average |

**Who struggles:** AP clerks (all 130 tickets; 16% in German) and support agents in *Finance & Integrations*, especially in their first three months.

**What's missing:** less than it first looked. C003 already gives a next step for each block reason, says who can release an invoice, and explains that a posted goods receipt triggers an automatic re-check. Two things are missing:
- what to do when the **Release** button is missing (the user lacks the permission *Release blocked invoices*);
- a clear rule for support agents on when to escalate to engineering (now set in [`support_policy.md`](../../spendstone_world/support_policy.md)).

The bot still couldn't answer 21 times although C003 covers most cases, so part of the problem is the bot not finding or using C003, not missing content. Module 3 should check this. Writing a second long article would duplicate C003, so the content below stays small for customers and puts the weight on support agents.

**Open point:** the product facts say finance admins edit *Roles and scope*, but not whether *Release blocked invoices* can be granted on its own or only comes with the AP clerk role. To confirm before the article is approved.

**Content to create (Module 2 agent, English and German)**
1. **Short help article:** "No Release button on a blocked invoice?": what the permission is, who to ask (the finance admin), and a link to C003 for the block reasons.
2. **Quiz for support agents** (5 questions): spot the block reason, the right next step, and when *not* to escalate.
3. **Mini training for new agents:** "Matching: when a block is not a bug", built on C003 and the escalation rule in `support_policy.md`.

**Success metrics (Module 3)**

| Metric | Baseline Apr–Jun 2025 | Proposed target Apr–Jun 2026 |
|---|---:|---:|
| Tickets on this theme | 33 | −25% |
| Bot resolution rate | 25% | 45% |
| Unnecessary escalations | 7 | ≤ 2 |
| Wrong-answer rate, agents in first 3 months | 50% (all 2025) | below 20% |

**Linked:** the 24 setup errors (tolerances set too tight at onboarding) are part of [EB-T2](../../01_code_or_coach/backlog/enablement_briefs.md#eb-t2).
