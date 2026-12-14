# Backlog: from findings to work

Plan step 9 turns the analysis into work for two teams.

| File | For | What it is |
|---|---|---|
| [`evidence_packs.md`](evidence_packs.md) | Everyone | The facts per theme, built by code (`step9_evidence_packs.py`): volume, timing, causes, who asks, satisfaction, bot and agent performance, business value, April–June 2025 baseline |
| [`user_stories.md`](user_stories.md) | Product | Five stories for the themes a product change would fix, plus smaller Code items for bug triage |
| [`enablement_briefs.md`](enablement_briefs.md) | Enablement | Three briefs that **Module 2's AI agent** turns into help content, and two team briefs (support agents, implementation consultants) |

**How they were made:** code builds the evidence packs, and the stories and briefs are drafted with Claude from those packs and reviewed by the analyst. Every number traces back to a pack. Details that need the ticket text (for example, *which* rule fails most often) are marked "to confirm from ticket text".

**Data:** currently the answer key (the "perfect classifier" view). After the AI classification runs, re-run `step9_evidence_packs.py` and refresh the drafts.
