# DAX measures

Create these in a measures table (*Home > Enter data*, name it `_Measures`, delete its column after adding the first measure). Each measure has a one-line explanation. The same logic drives the HTML preview, so both always show the same numbers.

Display folders in brackets keep the field list tidy.

## Volume [Volume]

```dax
Tickets = COUNTROWS ( fact_tickets )
```
Number of tickets in the current filter.

```dax
Known-cause tickets = CALCULATE ( [Tickets], fact_tickets[cause] <> "unclear" )
```
Tickets whose cause could be decided. Used as the base for shares, so Unclear tickets don't dilute them.

## Bot [Bot]

```dax
Bot conversations = CALCULATE ( [Tickets], fact_tickets[handled_by] <> "agent_only" )
```
Tickets where the bot answered first (in-app chat).

```dax
Solved by bot alone = CALCULATE ( [Tickets], fact_tickets[handled_by] = "bot_only" )
```

```dax
Bot resolution rate = DIVIDE ( [Solved by bot alone], [Bot conversations] )
```
Share of chats the bot solved without a support agent. Format as percentage.

```dax
Bot couldn't answer = CALCULATE ( [Tickets], fact_tickets[handling] = "bot_couldnt_answer" )
```
Chats the bot handed over because the help center had no answer: the knowledge-base gaps.

## Support agents [Support agents]

```dax
Agent tickets = CALCULATE ( [Tickets], fact_tickets[handled_by] <> "bot_only" )
```

```dax
Wrong answers (agents) = CALCULATE ( [Tickets], fact_tickets[handling] = "wrong_answer_agent" )
```

```dax
Wrong-answer rate = DIVIDE ( [Wrong answers (agents)], [Agent tickets] )
```
Share of agent-handled tickets where the agent's answer was wrong or incomplete. Show it by `fact_tickets[agent_experience_group]` only, never by agent.

```dax
Unnecessary escalations = CALCULATE ( [Tickets], fact_tickets[handling] = "unnecessary_escalation" )
```
Tickets sent to engineering that turned out to work as designed.

## Satisfaction [Satisfaction]

```dax
Ratings = COUNT ( fact_tickets[csat] )
```

```dax
Avg satisfaction = AVERAGE ( fact_tickets[csat] )
```
Average score from 1 to 5. Empty scores are ignored. Format with two decimals.

## Cost [Cost]

```dax
Support cost € =
VAR AgentRate = MAX ( assumptions[agent_cost_per_hour] )
VAR EngRate = MAX ( assumptions[engineering_cost_per_hour] )
VAR EngHours = MAX ( assumptions[engineering_hours_per_escalation] )
VAR BotCost = MAX ( assumptions[bot_cost_per_conversation] )
RETURN
    SUM ( fact_tickets[handle_minutes] ) / 60 * AgentRate
        + CALCULATE ( [Tickets], fact_tickets[escalated] = TRUE () ) * EngHours * EngRate
        + [Bot conversations] * BotCost
```
Agent time, engineering time for escalations, and bot conversations, at the rates in `assumptions`.

```dax
Revenue at risk € =
VAR Threshold = MAX ( assumptions[low_satisfaction_max] )
VAR Churn = MAX ( assumptions[churn_risk_after_bad_experience] )
VAR UnhappyClients =
    CALCULATETABLE (
        VALUES ( fact_tickets[client_id] ),
        NOT ISBLANK ( fact_tickets[csat] ),
        fact_tickets[csat] <= Threshold
    )
RETURN
    SUMX (
        UnhappyClients,
        LOOKUPVALUE ( dim_client[contract_value_eur], dim_client[client_id], fact_tickets[client_id] )
    ) * Churn
```
Yearly revenue of clients with at least one bad experience (satisfaction of 2 or lower), each client counted once, times the churn risk. The `NOT ISBLANK` line matters: in DAX an empty score would otherwise count as "2 or lower".

```dax
Cost of the problems € = [Support cost €] + [Revenue at risk €]
```
Full year 2025 (`dim_date[year]` = 2025): **€170,111**, the base case in `business_case.xlsx`. If your card shows a different number, check the `assumptions` table and the relationships.

## Code or Coach [Code or Coach]

```dax
Product share = DIVIDE ( CALCULATE ( [Tickets], dim_cause[owner] = "Product" ), [Known-cause tickets] )
```
Share of tickets a product fix could prevent (cause = Code).

```dax
Enablement share = DIVIDE ( CALCULATE ( [Tickets], dim_cause[owner] = "Enablement" ), [Known-cause tickets] )
```
Share of tickets better knowledge could prevent (Coach users or Coach team).

## Onboarding [Onboarding]

```dax
Share in first 90 days = DIVIDE ( CALCULATE ( [Tickets], fact_tickets[first_90_days] = TRUE () ), [Tickets] )
```

```dax
Setup errors in first 90 days = CALCULATE ( [Share in first 90 days], fact_tickets[cause] = "coach_team" )
```

```dax
Other tickets in first 90 days = CALCULATE ( [Share in first 90 days], fact_tickets[cause] <> "coach_team" )
```

## Labels [Labels]

```dax
Label source = "Labels: " & MAX ( fact_tickets[label_source] )
```
Shown in the page footer, so every screenshot says whether it uses the answer key or the AI's labels.

## Impact page [Impact]

The Impact page compares April–June 2026 with April–June 2025. The measures set the quarters themselves, so the page needs no date filter. Definitions and traps: `docs/metric_definitions.md`.

```dax
Tickets Q2 2025 = CALCULATE ( [Tickets], dim_date[year] = 2025, dim_date[quarter] = "Q2" )
```

```dax
Tickets Q2 2026 = CALCULATE ( [Tickets], dim_date[year] = 2026, dim_date[quarter] = "Q2" )
```

```dax
Naive change =
VAR Ratio = DIVIDE ( [Tickets Q2 2026], [Tickets Q2 2025] )
RETURN IF ( NOT ISBLANK ( Ratio ), Ratio - 1 )
```
This spring against last spring. Overstates the effect of the content, because it includes the general drop.

```dax
Control change =
VAR Ratio =
    CALCULATE (
        DIVIDE ( [Tickets Q2 2026], [Tickets Q2 2025] ),
        REMOVEFILTERS ( dim_theme ),
        dim_theme[impact_group] = "control"
    )
RETURN Ratio - 1
```
The change in the ten untouched themes together: what would have happened anyway. Ignores any theme filter on purpose.

```dax
Fair change =
VAR Ratio = DIVIDE ( [Tickets Q2 2026], [Tickets Q2 2025] )
RETURN IF ( NOT ISBLANK ( Ratio ), DIVIDE ( Ratio, 1 + [Control change] ) - 1 )
```
The change the content explains: the theme's change, divided by the control change. Format all three changes as `+0%;-0%;0%`.

```dax
Ticket target = MAX ( dim_theme[ticket_target] )
```

```dax
Ticket result =
VAR Target = [Ticket target]
RETURN
    IF (
        NOT ISBLANK ( Target ),
        IF ( [Fair change] <= Target, "met", IF ( [Fair change] < 0, "partly met", "not met" ) )
    )
```
Judged on the **fair** change, never the naive one.

```dax
Bot resolution Q2 2025 = CALCULATE ( [Bot resolution rate], dim_date[year] = 2025, dim_date[quarter] = "Q2" )
```

```dax
Bot resolution Q2 2026 = CALCULATE ( [Bot resolution rate], dim_date[year] = 2026, dim_date[quarter] = "Q2" )
```

```dax
Bot target = MAX ( dim_theme[bot_target] )
```

```dax
Bot couldn't answer Q2 2025 = CALCULATE ( [Bot couldn't answer], dim_date[year] = 2025, dim_date[quarter] = "Q2" )
```

```dax
Bot couldn't answer Q2 2026 = CALCULATE ( [Bot couldn't answer], dim_date[year] = 2026, dim_date[quarter] = "Q2" )
```

```dax
Unnecessary escalations Q2 2025 = CALCULATE ( [Unnecessary escalations], dim_date[year] = 2025, dim_date[quarter] = "Q2" )
```

```dax
Unnecessary escalations Q2 2026 = CALCULATE ( [Unnecessary escalations], dim_date[year] = 2026, dim_date[quarter] = "Q2" )
```

```dax
Agent tickets (training window) = CALCULATE ( [Agent tickets], fact_tickets[in_training_window] = TRUE () )
```

```dax
Wrong-answer rate (training window) = CALCULATE ( [Wrong-answer rate], fact_tickets[in_training_window] = TRUE () )
```
Blocked invoices, 1 April to 24 May 2026, when one training wave was trained and the other not yet. Show it by `fact_tickets[agent_training_status]` only, never by agent.

```dax
Training note = IF ( [Agent tickets (training window)] < 10, "Too few tickets to judge", "" )
```

```dax
Approvers = COUNTROWS ( fact_adoption )
```

```dax
Adoption rate = DIVIDE ( CALCULATE ( [Approvers], fact_adoption[set_substitute] = TRUE () ), [Approvers] )
```
Share of approvers who set a substitute in April to June. Format as percentage.

```dax
Nudge effect (points) =
VAR A = CALCULATE ( [Adoption rate], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "A" )
VAR B = CALCULATE ( [Adoption rate], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "B" )
RETURN ( A - B ) * 100
```
Group A (article and reminders) minus group B (article only). The groups were chosen at random, so this is the fair comparison. Format as `+0" pts"`.

```dax
Nudge effect range =
VAR A = CALCULATE ( [Adoption rate], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "A" )
VAR B = CALCULATE ( [Adoption rate], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "B" )
VAR nA = CALCULATE ( [Approvers], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "A" )
VAR nB = CALCULATE ( [Approvers], fact_adoption[year] = 2026, fact_adoption[nudge_group] = "B" )
VAR SE = SQRT ( A * ( 1 - A ) / nA + B * ( 1 - B ) / nB )
RETURN
    "95% range +" & FORMAT ( ( A - B - 1.96 * SE ) * 100, "0" ) & " to +" & FORMAT ( ( A - B + 1.96 * SE ) * 100, "0" )
```

## Expected values: Diagnose (2025, `dim_date[year]` = 2025)

Use these to check the build.

| Measure | Value |
|---|---:|
| Tickets | 1,000 |
| Bot resolution rate | 44% |
| Wrong-answer rate | 12% |
| Avg satisfaction | 3.50 (446 ratings) |
| Cost of the problems € | €170,111 |
| Product share / Enablement share | 28% / 57% |
| Setup errors in first 90 days | 70% |

## Expected values: Impact

| Measure | Filter | Value |
|---|---|---:|
| Fair change / Naive change | theme 4 (`TH04`) | −44% / −50% |
| Fair change / Naive change | theme 3 (`TH03`) | −15% / −24% |
| Control change | none | −11% |
| Bot resolution Q2 2025 → Q2 2026 | theme 4 / theme 3 | 20% → 63% / 25% → 35% |
| Bot couldn't answer Q2 2025 → Q2 2026 | theme 4 | 7 → 1 |
| Unnecessary escalations Q2 2025 → Q2 2026 | theme 3 | 7 → 2 |
| Adoption rate | 2026, group A / group B | 40% / 25% |
| Nudge effect (points) | none | +15 (range +6 to +24) |
| Wrong-answer rate (training window) | trained / not yet trained | 17% (6 tickets) / 20% (5 tickets) |
