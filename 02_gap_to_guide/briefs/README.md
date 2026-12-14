# Briefs for the Module 2 agent

One file per enablement brief from Module 1. The n8n workflow reads this folder every quarter and works on the first brief with `status: ready` that is not yet in `evaluation/decision_log.csv`.

The lines between the `---` at the top tell the workflow what to do:

| Field | Meaning |
|---|---|
| `brief_id`, `version` | Which brief, and which version of it |
| `status` | `ready` = the agent may work on it; `waiting` = something is missing; `done` = approved |
| `outputs` | What to create: `article`, `bot_answer`, `agent_quiz`, `training` |
| `content_ids` | The content ID for each output except the bot answer, which is stored with its article's ID |

**Adding a new brief:** copy one file, change these fields, paste the brief text below them, and set `status: ready`. The next quarterly run (or **Run now**) picks it up.
