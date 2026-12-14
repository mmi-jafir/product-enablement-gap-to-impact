# Enablement briefs

*Draft v1.1 · drafted with Claude from [`evidence_packs.md`](evidence_packs.md), reviewed by the analyst.*
*Changes in v1.1 (9 Dec 2026), after checking the briefs against the help center and product facts: EB-1's gap corrected (C003 already covers most next steps); the escalation rule moved to [`support_policy.md`](../../spendstone_world/support_policy.md); EB-2's likely confusion points confirmed against C004; EB-3's sources and open point added. Numbers unchanged.*
*Data: answer key ("perfect classifier" view). Numbers are refreshed once the AI labels exist.*

These are the "Coach" side of Code or Coach: themes where **better knowledge** would prevent most tickets. Each brief says what the gap is, who it affects, what content to create, and how success will be measured in Module 3.

| Brief | For | Used by |
|---|---|---|
| [EB-1](#eb-1) · Invoice blocked in matching | Customers and support agents | **Module 2 agent** |
| [EB-2](#eb-2) · New approval rules editor | Customers (finance admins) | **Module 2 agent** |
| [EB-3](#eb-3) · Approval stuck, approver away | Customers and the bot | **Module 2 agent** |
| [EB-T1](#eb-t1) · Support agents' first three months | Spendstone support team | Enablement memo (staff) |
| [EB-T2](#eb-t2) · Setup errors at onboarding | Implementation consultants | Enablement memo (staff) |

The first three are the top three themes by Enablement priority in the [business case](../deliverables/business_case_summary.md). **Next in line:** *Supplier asks when they will be paid*, the lowest satisfaction of all themes (2.92) with no help article, so a cheap quick win (see the end of this file).

**Proposed targets** are starting points for discussion, not commitments. Module 3 compares April–June 2026 with April–June 2025, and with themes that were not fixed, to rule out seasonal effects.

---

<a id="eb-1"></a>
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

**Linked:** the 24 setup errors (tolerances set too tight at onboarding) are part of [EB-T2](#eb-t2).

---

<a id="eb-2"></a>
## EB-2 · New approval rules editor

**Enablement priority 2** · €18,971 a year · "Coach now, Code later"

**The gap in one line:** since the redesign on 2 June 2025, finance admins keep struggling with the editor, even though a good article exists. The help isn't reaching them at the moment they need it.

| Evidence | |
|---|---|
| Tickets | 90 in seven months; 70 caused by users not knowing how (78%) |
| Satisfaction | 3.11, 0.39 below average |
| Bot | solves 64% of chats, yet tickets continue: 18 in June, still 7–8 a month at year-end |
| Article | C004 exists and covers the main pitfalls in its *Common questions* |

**Who struggles:** finance admins (all 90 tickets; 16% in German).

**What's missing:** knowledge at the moment of need. **To confirm from ticket text:** the top three confusion points. Likely candidates, all checked against C004 on 9 Dec 2026 and covered there: rule order (the first matching rule wins), changes that stay drafts until published, and which approval step type to use.

**Content to create (Module 2 agent, English and German)**
1. **Short troubleshooting article:** "My approval rule doesn't apply: 3 things to check", written as the bot's first answer for this theme.
2. **Mini training for finance admins** (10 minutes): build, test and publish one rule, using *Test a rule*.
3. **Quiz for support agents:** diagnose three common "my rule doesn't work" cases.

**Success metrics (Module 3)**

The editor launched in June 2025, so April–June 2025 has only one month of data. **The fair baseline is July–September 2025.**

| Metric | Baseline Jul–Sep 2025 | Proposed target Apr–Jun 2026 |
|---|---:|---:|
| Tickets on this theme | 46 (15 a month) | −30% |
| Bot resolution rate | 63% | 75% |

**Hand-off to Product:** if tickets stay high after this guidance, that's the evidence for the redesign in [US-5](user_stories.md#us-5--approval-rules-editor-collect-the-evidence-for-a-redesign).

---

<a id="eb-3"></a>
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

---

<a id="eb-t1"></a>
## EB-T1 · Support agents' first three months

**For:** the support team lead. **Reported by experience group only, never by individual.**

| Experience | Tickets handled | Wrong-answer rate |
|---|---:|---:|
| 0–3 months | 53 | **34%** (95% range about 23–47%) |
| 3–12 months | 205 | 13% |
| 12+ months | 392 | 9% |

New agents give wrong answers about 3× as often. 11 of their 18 wrong answers are on **invoice matching**. The sample is small (53 tickets), so the range is wide, but even its lower end is well above the other groups.

**Proposed actions**
- Add EB-1's matching training and quiz to the first week of onboarding.
- A colleague reviews each new agent's first 20 matching answers.
- Apply the escalation rule in [`support_policy.md`](../../spendstone_world/support_policy.md) before any matching ticket goes to engineering.

**Measure:** the wrong-answer rate of agents in their first three months, April–June 2026 vs 2025.

---

<a id="eb-t2"></a>
## EB-T2 · Setup errors at onboarding

**For:** the head of implementation. **Reported by experience group only, never by individual consultant.**

| Evidence | |
|---|---|
| Timing | **70%** of setup-error tickets come in a client's first 90 days, vs 4% of all other tickets |
| Who onboarded | 86% of those early tickets come from clients onboarded by consultants with under 12 months' experience |
| Most common settings | approval routing and cost-centre owners (30), DATEV account mapping (30), user roles and scope (28), matching tolerances (24), SAP connector setup (18) |

**Proposed actions**
- A go-live checklist for these five settings, with a peer review by a senior consultant before go-live.
- Pair consultants in their first year with a senior for their first onboardings.
- A health check on day 30 after go-live, using the same five settings.

**Measure:** setup-error tickets in the first 90 days of clients going live in 2026, vs 2025.

---

## Next in line: supplier payment status (quick win)

*Supplier asks when they will be paid* has **the lowest satisfaction of all themes** (2.92, 0.58 below average), the bot solves only 6% of chats, and there is **no help article**, although the portal shows payment status in the *Payment* column. One short article (English and German) and a bot answer would likely fix most of the 22 tickets caused by suppliers not knowing where to look. The other 14 depend on the client's own approval and payment terms, which the article should explain too.
