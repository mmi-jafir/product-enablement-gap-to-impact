# Weekly reminders (n8n)

Module 3's second n8n job, and the plan's other recurring task: **every Monday**, it works out who should get a reminder and saves the week's send list to GitHub.

| Who | Gets a reminder when | Message |
|---|---|---|
| Approvers at pilot clients | Their client's reminder start date has passed, it's holiday season, and they haven't set a substitute this season | English or German, pointing to article C026 and **Profile > Out of office** (German: **Profil > Abwesenheit**) |
| Finance & Integrations support agents | They haven't completed the matching training (C029) yet | Complete the training and quiz this week |

```mermaid
flowchart LR
    T[Every Monday<br/>or Run now] --> R[Read users, staff, pilot groups,<br/>substitute log, training log]
    R --> P[Pick recipients<br/>fixed rules, safety cap]
    P --> W[Save send list<br/>to GitHub]
```

No AI is involved: deciding who gets a reminder must be exact and repeatable, so it is plain code. **In a real deployment**, the last step would call Spendstone's in-app messaging; here the send list itself is the output.

## Setup

The same as Module 2's workflow ([`02_gap_to_guide/n8n/SETUP.md`](../../02_gap_to_guide/n8n/SETUP.md)), with one key fewer: it only needs the **GitHub** credential.

1. Import [`weekly_nudges.json`](weekly_nudges.json) into n8n Cloud.
2. Select the GitHub credential in the three GitHub nodes (**Read files**, **Get current version**, **Save to GitHub**).
3. In **Settings**, enter your GitHub user name.
4. Click **Execute workflow**. With the default settings, it replays the first reminder day of the 2026 pilot (`as_of_date: '2026-05-04'`) in **test mode**. The send list appears in `03_proof_of_impact/test_runs/nudges_2026-05-04.csv`: 278 approvers and 3 agents.

**For real use:** set `as_of_date: ''` (today), set `season_start` and `season_end` for the coming holiday season, set `test_mode: false`, and activate the workflow. Send lists then go to `03_proof_of_impact/nudges/`.

## Safety rules

- **Safety cap:** a run that would message more than `max_recipients` people stops with an error instead of sending.
- **Test mode** is on by default.
- **Only IDs in the send list:** no names or contact details.

## How it was tested

In a local n8n (version 1.123) against a fake GitHub, for four pilot weeks: 4 May, 25 May, 29 June and 6 July 2026. In every week, the send list contained **exactly the same people** as the reminders recorded in the generated data (`learning_events.csv`), which the generator built from the same rules in `spec_after.md`. Only group A was contacted; German-speaking approvers got the German text; agents stopped getting reminders once trained; nothing was sent after the season ended.
