# Spec: April–June 2026 data ("after")

*The recipe for Module 3's synthetic data, written from what Module 2 actually built. Like the 2025 ticket spec, the effects below are **designed**: Module 3 demonstrates the measurement method, not a real discovery. All numbers are set by code with Module 1's seed (42); no AI-written ticket texts this time (the metrics only need structured fields). Built by [`data_generation/make_2026_data.py`](data_generation/make_2026_data.py) and verified by [`data_generation/check_2026_data.py`](data_generation/check_2026_data.py).*

## 1. What was fixed, and when

| Content | Fixes | Published |
|---|---|---|
| C027 article + bot answer | Theme 3 (invoice blocked in matching): customers and bot | 16 Feb 2026 |
| C028 quiz, C029 training | Theme 3: support agents | 16 Feb 2026 (training in two waves, see 4) |
| C026 article + bot answer | Theme 4 (approval stuck, approver away): customers and bot | 2 Mar 2026 |

The bot uses each article from its publication date. Nothing else changed in the help center in 2026. Theme 5 (approval editor) is **not** fixed: EB-2 is still waiting.

## 2. Volumes: one general drop, two real effects

**The trap.** Spendstone's clients cut costs in 2026 and buy about 12% less: fewer purchase requests and invoices, so fewer tickets on **every** theme for that reason alone (visible in `monthly_usage`). A naive before/after comparison on the fixed themes therefore overstates what the content achieved.

For each theme, the generator first counts the real April–June 2025 tickets in the 2025 data, then sets the 2026 expected count:

> **2026 tickets = 2025 tickets (same quarter) × 0.88 (fewer users) × fix effect**

Counts are rounded and set exactly, as in Module 1, so the planted findings are guaranteed to appear. Details that carry no finding (satisfaction, minutes, tags, cause within a theme) are copied from a similar 2025 ticket of the same theme.

| Theme | 2025 (Apr–Jun) | Fix effect | Expected 2026 | Naive change | Fair change (vs control) |
|---|---:|---:|---:|---:|---:|
| 4 Approval stuck, approver away | 16 | **× 0.55** | 8 | −50% | **−44%** |
| 3 Invoice blocked in matching | 33 | **× 0.85** | 25 | −24% | **−15%** |
| Control themes (see below) | 141 | × 1.00 | 125 | −11% | 0 |

**Control themes** (not fixed, stable in both years): 2, 6, 7, 9, 10, 11, 12, 13, 14, 15.
**Excluded from the control**, with the reason stated in the readout: theme 1 (the e-invoice launch spike in 2025 makes 2025 untypical; 2026 = 0.6 × 2025), theme 5 (launched June 2025, so no fair spring baseline; 2026 = 0.88 × its July–September 2025 monthly level), theme 8 (SAP connector launched September 2025, no 2025 spring data; 2026 = 0.88 × its October–December 2025 monthly level).

Total: 258 tickets, the same as April–June 2025: themes 5 and 8 didn't exist yet in spring 2025. All other ticket settings (language, channel, tags, cause mix within a theme, clients) follow the 2025 spec.

## 3. Bot and handling

**Bot resolution rate** = bot-only tickets ÷ chat tickets (email tickets never reach the bot). Theme 4's 8 tickets in 2026 are all chats, 5 solved by the bot; theme 3 has 8 emails and 17 chats, 6 solved by the bot.


| Metric | Theme | 2025 (Apr–Jun) | Built-in 2026 | Brief target | Result |
|---|---|---:|---:|---:|---|
| Bot resolution rate | 4 | 20% | **62%** | 60% | Met |
| "Bot couldn't answer" | 4 | 7 | **1** | ≤ 1 | Met |
| Bot resolution rate | 3 | 25% | **35%** | 45% | **Partly met** |
| Unnecessary escalations | 3 | 7 | **2** | ≤ 2 | Met |
| Bot resolution rate | Control | from data | unchanged | — | — |

**Why theme 3's bot result falls short (designed, and consistent with Module 2):** article C003 already covered most next steps, so the gap was partly the bot not using C003, not missing content. C027 helps with the Release button, but most theme-3 chats are about block reasons. This sets up the readout's decision: fix how the bot finds C003 (a Product task), not more content.

When the bot answers a fixed theme after publication, its message cites C026 or C027 (`content_id_cited`) in 70% of chats.

## 4. Support agents: training in two waves

The six *Finance & Integrations* agents (who handle theme 3) complete the C029 training and C028 quiz in two waves, three agents each, with the same experience mix (one long-tenured, one about a year, one newer): **wave 1 = ST01, ST04, ST05; wave 2 = ST02, ST03, ST06.** Theme-3 tickets alternate between the waves.

| Wave | Training completed | Untrained until |
|---|---|---|
| 1 | 9–13 March 2026 | — |
| 2 | 25–29 May 2026 (delayed by a busy month-end) | 24 May |

Wrong-answer rate on theme-3 tickets: **8% after training, 25% before**. From April to 24 May, wave 1 (trained) and wave 2 (not yet trained) are the **trained vs similar untrained** comparison.

**Honest limit, built in on purpose:** theme 3 has about 25 tickets in the quarter, about two thirds handled by agents, so the comparison window holds only **about 5 agent-handled theme-3 tickets per wave**. The difference can't be told apart from chance. The readout says so, and what it would take to confirm the effect (more time or more agents). Results are reported **by wave only, never by agent**.

## 5. Customers: substitute adoption and a nudge pilot

**Metric:** share of active approvers who set a substitute (**Profile > Out of office**) at least once in the quarter. Baseline April–June 2025: **10%**.

**Nudge pilot (randomised).** From 4 May 2026, n8n sends a weekly reminder ("set a substitute before your summer holiday") to approvers at a random half of client companies (group A), until they set one. Group B gets it from July, after the quarter. Support agents who haven't done the C029 training also get a weekly reminder from 4 May, until they complete it. The workflow is [`n8n/weekly_nudges.json`](n8n/weekly_nudges.json); its send lists match the reminders in `learning_events` exactly.

| Group | Built-in adoption Apr–Jun 2026 | What it shows |
|---|---:|---|
| A (article + nudge) | **40%** | |
| B (article only) | **25%** | |
| Fair nudge effect | A − B = **+15 points** | Random assignment, so the groups are comparable |
| Naive "effect" for A | 40% − 10% = +30 points | Overstates: mixes the nudge with the article and the general trend |

Reported by group and client size, never by person.

## 6. Usage and learning data

| Table | 2026 rows | Built-in pattern |
|---|---|---|
| `learning_events` | article views, quiz and training completions | C026: viewed by about 15% of active approvers and requesters; C027: about 10% of AP clerks; C028/C029: all six F&I agents, by wave |
| `monthly_usage` | one row per user, feature and month (April–June 2025 and 2026) | `purchase_requests` for requesters and approvers, 12% lower in 2026; `substitute` as in section 5 |
| `tickets`, `answer_key` | all 2025 tickets (from Module 1's skeletons) plus the 258 tickets of 2026, with a `period` column | As sections 2–4 |
| `messages_2026` | senders, times and article citations; placeholder text | As section 3 |
| `nudge_pilot` | one row per client: group A or B, nudge start | As section 5 |
| `substitute_set_events` | the day each approver set a substitute (a product event log) | As section 5; read by the weekly reminder workflow |

## 7. Planted findings: what the measurement should discover

| # | Finding | Used in |
|---|---|---|
| 1 | The naive comparison overstates both fixes; the fair one (vs control themes) shows theme 4 about −45%, theme 3 about −15% | Impact readout, main point |
| 2 | Theme 4 meets every target: the missing article was the real gap | Impact readout |
| 3 | Theme 3 meets the escalation target but not the bot target: the bot still doesn't use C003 well | Impact readout: decision for Product |
| 4 | Trained agents give fewer wrong answers, but one quarter with six agents can't prove it | Impact readout: method note |
| 5 | The nudge adds about 15 points of substitute adoption on top of the article (randomised pilot) | Impact readout: roll out to group B |

## 8. How to build and check

```
python 03_proof_of_impact/data_generation/make_2026_data.py
python 03_proof_of_impact/data_generation/check_2026_data.py
```

Inputs from Module 1: `config.py` (seed, roles, teams), the master data, and the 2025 ticket skeletons (`work/ticket_skeletons.csv`, made by step 3 without any API call). The 2025 baselines are counted from the skeletons and match the enablement briefs. When Module 1's AI runs are done, its tickets come from the same skeletons, so these baselines stay valid.
