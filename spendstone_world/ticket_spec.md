# Ticket spec: 2025 data

*The recipe for the 1,000 synthetic Spendstone tickets from January–December 2025. The April–June 2026 "after" data gets its own spec in Module 3, because it depends on which fixes Module 2 builds. The generator turns this file into a machine-readable `generation_spec.csv`.*

## Tickets per theme and cause

Themes are sorted by size. Causes follow the [decision rule](../docs/decision_rule.md).

| # | Theme | Total | Code | Coach team | Coach users | Other | Unclear | Timing |
|---|---|---|---|---|---|---|---|---|
| 3 | Invoice blocked in matching | 130 | 10 | 24 | 83 | 8 | 5 | Even |
| 1 | E-invoice rejected | 120 | 80 | 4 | 20 | 12 | 4 | Only from March (launch 3 March), spike in the first months |
| 5 | New approval editor confusing | 90 | 14 | 0 | 70 | 2 | 4 | Only from June |
| 4 | Approval stuck, approver away | 80 | 6 | 4 | 64 | 4 | 2 | Peaks in summer and December holidays |
| 9 | Supplier can't log in | 75 | 8 | 4 | 52 | 8 | 3 | Even |
| 2 | Invoice data read wrongly | 70 | 55 | 0 | 8 | 4 | 3 | Even |
| 8 | SAP connector errors | 60 | 32 | 18 | 0 | 6 | 4 | Only from September |
| 12 | Licence and billing | 60 | 0 | 0 | 2 | 58 | 0 | Peaks in January (renewals) |
| 7 | DATEV export rejected | 55 | 14 | 30 | 0 | 8 | 3 | Peaks at month-end |
| 11 | Non-catalogue request | 50 | 8 | 4 | 32 | 4 | 2 | Even |
| 14 | Can't see or approve invoices | 50 | 6 | 28 | 9 | 4 | 3 | Even |
| 6 | Request to wrong approver | 45 | 4 | 30 | 7 | 2 | 2 | Even |
| 13 | Duplicate invoice issues | 40 | 28 | 0 | 8 | 2 | 2 | Even |
| 15 | Supplier asks when paid | 40 | 2 | 0 | 22 | 14 | 2 | Even |
| 10 | Bank details change on hold | 35 | 3 | 4 | 23 | 4 | 1 | Even |
| | **Total** | **1,000** | **270 (27%)** | **150 (15%)** | **400 (40%)** | **140 (14%)** | **40 (4%)** | |

## Other settings

| Setting | Value |
|---|---|
| **Handled by** | Bot only 35% · bot then support agent 45% · support agent only (email) 20% |
| **Handling quality** | Handled well 65% · bot couldn't answer 10% · wrong answer by support agent 8% · wrong answer by bot 6% · too many back-and-forths 6% · unnecessary escalation 5% |
| **Language** | 20% German overall; higher for DATEV (50%) and e-invoices (35%), because these are German-specific topics |
| **Visible tags** | 70% correct · 15% wrong · 15% missing |
| **Messiness** | Typos, two problems in one ticket, vague wording; about 10% deliberately tricky (on top of the 4% Unclear) |
| **Fake personal details** | About 15% of tickets contain a made-up name, email, phone number or IBAN, for the redaction test |
| **Help center** | 25 articles in English and German (12 linked to a theme, 13 general); **no article** for themes 4, 12 and 15; theme 5's article published in June, theme 1's in March, theme 8's in September |
| **Visible tag list** | About 20 tags, each theme with one correct tag; defined in `data_generation/tag_vocabulary.csv` |

## Per-theme settings and eligibility rules (v2.3)

The overall percentages above are totals. To plant the findings, some settings differ by theme; `generation_spec.csv` holds the exact numbers.

| Setting | Per-theme rule |
|---|---|
| Handled by | Themes 4 and 15 are mostly bot then support agent (about 85%), so that most "bot couldn't answer" cases land there |
| Handled by | Theme 3 reaches a support agent in about 80% of tickets (blocked invoices usually need a person), leaving room for findings 6 and 7 |
| Handled by | Theme 12 (billing) is half email, because contract questions need a human |
| Bot couldn't answer | More than half of the 100 cases in themes 4 and 15 |
| Unnecessary escalation | About 30 of the 50 cases in theme 3 |
| Wrong answer by support agent | New agents (0–3 months) about 3× the rate of others, mostly on theme 3 |
| Visible tags | About half wrong or missing in themes 3 and 13; about a quarter elsewhere, so 30% overall |
| Language | German tickets that reach a support agent go to one of the five German speakers |
| Client fit | DATEV tickets come from DATEV clients, SAP tickets from SAP clients; no ticket before the client's go-live or the user's account date |

**Eligibility rules:** support agent only (email) tickets can't get a bot handling label; bot only tickets can't get a support agent label or an escalation; "bot couldn't answer" needs a handover from bot to support agent.

## Planted findings: what the analysis should discover

| # | Finding | How it's planted | Used in |
|---|---|---|---|
| 1 | **Coach now, Code later:** the new approval editor confuses users even though a good article exists | Theme 5: 90 tickets from June, 70 of them Coach users, low satisfaction scores | Product memo |
| 2 | **Knowledge base gaps:** the bot fails where articles are missing | Themes 4 and 15 have no article; most "bot couldn't answer" cases happen there | Enablement memo (users) |
| 3 | **E-invoice launch problems:** the validator is too strict | Theme 1 jumps after March; 80 of 120 are Code | Product memo |
| 4 | **SAP connector:** a product problem *and* a setup problem | Theme 8: 32 Code bugs plus 18 setup errors by consultants | Both memos |
| 5 | **Onboarding setup errors** cluster early | 70% of Coach team tickets come in clients' first 90 days, mostly from clients onboarded by consultants with under 12 months' experience | Enablement memo (team) |
| 6 | **New support agents need matching training** | Agents with 0–3 months' experience give wrong answers about 3× more often, mostly on theme 3 | Enablement memo (team) |
| 7 | **Unnecessary escalations** come from one topic | About 60% of them are in theme 3, closed as "works as designed" | Enablement memo (team) |
| 8 | **Tags can't be trusted** | 30% of tags are wrong or missing, worst in themes 3 and 13 | Product memo (method note) |

Finding 5 is reported by experience group, never by individual consultant, in line with the team-level rule.

**Honesty note for the README:** these patterns were designed into the data. The project demonstrates the method (classification, evaluation, prioritisation and business case), not the discovery of a real trend.
