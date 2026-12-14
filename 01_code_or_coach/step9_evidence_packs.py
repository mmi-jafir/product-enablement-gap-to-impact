"""
Plan step 9 (part 1): evidence packs for the backlog.

For every theme, the facts a Product or Enablement lead needs before acting:
volume and timing, causes, who asks and in which language, satisfaction,
how the bot and support agents performed, business value, and the
April-June 2025 baseline that Module 3 compares against.

The user stories and enablement briefs in backlog/ are drafted from these
packs, so every number in them can be traced back here.

People data is reported by experience group only, never by individual
(works council rules in Germany).

Run from the repo root:  python 01_code_or_coach/step9_evidence_packs.py
Output: backlog/evidence_packs.md (readable) and backlog/evidence_packs.json
"""
import json
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

MODULE = Path(__file__).resolve().parent
REPO = MODULE.parent
OUT = MODULE / "backlog"
NEW_AGENT_DAYS = 91


def load():
    gen = MODULE / "data_generation"
    t = pd.read_csv(gen / "work" / "ticket_skeletons.csv", keep_default_na=False, parse_dates=["created_at"])
    md = REPO / "spendstone_world" / "master_data"
    clients = pd.read_csv(md / "clients.csv", parse_dates=["go_live_date", "contract_start"])
    staff = pd.read_csv(md / "staff.csv", parse_dates=["start_date"]).set_index("staff_id")
    themes = pd.read_csv(md / "themes.csv")
    t = t.merge(clients[["client_id", "accounting_system", "go_live_date", "contract_start", "onboarded_by"]], on="client_id")
    t["theme"] = t.theme_id.map(dict(zip(themes.theme_id, themes.theme_name)))
    t["csat"] = pd.to_numeric(t.csat, errors="coerce")
    t["days_live"] = (t.created_at - t.go_live_date).dt.days
    t["agent_days"] = [(c - staff.start_date[a]).days if a else None for c, a in zip(t.created_at, t.assigned_agent_id)]
    t["junior_onboarding"] = [(cs - staff.start_date[c]).days < 365 for cs, c in zip(t.contract_start, t.onboarded_by)]
    source = "Answer key: the 'perfect classifier' view"
    return t, themes, source


def business_values():
    """€ figures from business_case.xlsx, if Excel has calculated them."""
    path = MODULE / "deliverables" / "business_case.xlsx"
    ws = load_workbook(path, data_only=True)["Business case"]
    values = {}
    for r in range(4, ws.max_row + 1):
        name, cost = ws[f"A{r}"].value, ws[f"H{r}"].value
        if name and name != "Total" and cost is not None:
            values[name] = {"cost_of_problem": round(cost), "product_priority": round(ws[f"K{r}"].value),
                            "enablement_priority": round(ws[f"L{r}"].value), "savings_base": round(ws[f"O{r}"].value),
                            "rank": ws[f"R{r}"].value, "flag": ws[f"Q{r}"].value or ""}
    return values


def pack(g, all_t, value):
    bot = g[g.handled_by != "agent_only"]
    agent = g[g.handled_by != "bot_only"]
    monthly = g.groupby(g.created_at.dt.month).size().reindex(range(1, 13), fill_value=0)
    q2 = g[g.created_at.dt.month.isin([4, 5, 6])]
    q2_bot = q2[q2.handled_by != "agent_only"]
    new = agent[agent.agent_days < NEW_AGENT_DAYS]
    other = agent[agent.agent_days >= NEW_AGENT_DAYS]
    p = {
        "tickets": len(g),
        "causes": g.cause.value_counts().to_dict(),
        "first_month": int(monthly.ne(0).idxmax()),
        "peak_month": int(monthly.idxmax()),
        "monthly": monthly.tolist(),
        "who_asks": g.user_role.value_counts().to_dict(),
        "german_share": round((g.language == "de").mean(), 2),
        "avg_satisfaction": round(g.csat.mean(), 2),
        "satisfaction_vs_all": round(g.csat.mean() - all_t.csat.mean(), 2),
        "bot_conversations": len(bot),
        "bot_resolution_rate": round((bot.handled_by == "bot_only").mean(), 2) if len(bot) else None,
        "bot_couldnt_answer": int((g.handling == "bot_couldnt_answer").sum()),
        "wrong_answers_bot": int((g.handling == "wrong_answer_bot").sum()),
        "agent_tickets": len(agent),
        "wrong_answers_agent": int((g.handling == "wrong_answer_agent").sum()),
        "wrong_answer_rate_new_agents": round((new.handling == "wrong_answer_agent").mean(), 2) if len(new) else None,
        "wrong_answer_rate_other_agents": round((other.handling == "wrong_answer_agent").mean(), 2) if len(other) else None,
        "new_agent_tickets": len(new),
        "escalations": int((g.escalated == "yes").sum()),
        "bugs_confirmed": int((g.jira_resolution == "bug_confirmed").sum()),
        "unnecessary_escalations": int((g.handling == "unnecessary_escalation").sum()),
        "coach_team_in_first_90_days": round((g[g.cause == "coach_team"].days_live < 90).mean(), 2)
                                       if (g.cause == "coach_team").any() else None,
        "accounting_systems": g.accounting_system.value_counts().to_dict(),
        "baseline_apr_jun_2025": {
            "tickets": len(q2),
            "bot_resolution_rate": round((q2_bot.handled_by == "bot_only").mean(), 2) if len(q2_bot) else None,
            "bot_couldnt_answer": int((q2.handling == "bot_couldnt_answer").sum()),
            "wrong_answers_agent": int((q2.handling == "wrong_answer_agent").sum()),
            "avg_satisfaction": round(q2.csat.mean(), 2) if q2.csat.notna().any() else None,
        },
        "business_value": value,
    }
    return p


def cross_theme(t):
    """Patterns that span themes: onboarding setup errors, new-agent accuracy."""
    ct = t[t.cause == "coach_team"]
    early = ct[ct.days_live < 90]
    agent = t[t.handled_by != "bot_only"].copy()
    agent["group"] = pd.cut(agent.agent_days, [-1, NEW_AGENT_DAYS - 1, 364, 10 ** 6],
                            labels=["0-3 months", "3-12 months", "12+ months"])
    by_group = agent.groupby("group", observed=True).agg(
        tickets=("ticket_id", "size"),
        wrong_answer_rate=("handling", lambda s: round((s == "wrong_answer_agent").mean(), 2)))
    new_wrong = agent[(agent.group == "0-3 months") & (agent.handling == "wrong_answer_agent")]
    ue = t[t.handling == "unnecessary_escalation"]
    return {
        "coach_team_tickets": len(ct),
        "coach_team_in_first_90_days": round(len(early) / len(ct), 2),
        "other_tickets_in_first_90_days": round((t[t.cause != "coach_team"].days_live < 90).mean(), 2),
        "early_coach_team_from_junior_onboardings": round(early.junior_onboarding.mean(), 2),
        "coach_team_by_theme": ct.theme.value_counts().to_dict(),
        "wrong_answers_by_experience_group": by_group.reset_index().astype({"group": str}).to_dict("records"),
        "new_agent_wrong_answers_by_theme": new_wrong.theme.value_counts().to_dict(),
        "unnecessary_escalations_by_theme": ue.theme.value_counts().to_dict(),
        "bot_couldnt_answer_by_theme": t[t.handling == "bot_couldnt_answer"].theme.value_counts().to_dict(),
    }


def to_markdown(packs, cross, source):
    M = ["# Evidence packs", "", f"Data: {source}. Produced by `step9_evidence_packs.py`.", "",
         "People data is shown by experience group only, never by individual.", ""]
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    for name, p in sorted(packs.items(), key=lambda kv: -(kv[1]["business_value"] or {}).get("cost_of_problem", 0)):
        v = p["business_value"] or {}
        causes = ", ".join(f"{k} {n}" for k, n in p["causes"].items())
        M += [f"## {name}", "",
              f"| Fact | Value |", "|---|---|",
              f"| Tickets 2025 | {p['tickets']} (first in {month[p['first_month'] - 1]}, peak in {month[p['peak_month'] - 1]}) |",
              f"| Causes | {causes} |",
              f"| Who asks | {', '.join(f'{k} {n}' for k, n in p['who_asks'].items())} · German {p['german_share']:.0%} |",
              f"| Satisfaction | {p['avg_satisfaction']} ({p['satisfaction_vs_all']:+} vs all tickets) |",
              f"| Bot | resolution rate {p['bot_resolution_rate']:.0%} · couldn't answer {p['bot_couldnt_answer']} · wrong answers {p['wrong_answers_bot']} |" if p["bot_resolution_rate"] is not None else "| Bot | no bot conversations |",
              f"| Support agents | wrong answers {p['wrong_answers_agent']} of {p['agent_tickets']} · escalations {p['escalations']} (bugs confirmed {p['bugs_confirmed']}, unnecessary {p['unnecessary_escalations']}) |",
              f"| Business value | cost of the problem €{v.get('cost_of_problem', 0):,} · Product €{v.get('product_priority', 0):,} · Enablement €{v.get('enablement_priority', 0):,} · rank {v.get('rank', '-')} {('· ' + v['flag']) if v.get('flag') else ''} |",
              f"| Baseline Apr–Jun 2025 | {p['baseline_apr_jun_2025']} |", ""]
    M += ["## Across themes", "", "```json", json.dumps(cross, indent=1, ensure_ascii=False), "```"]
    return "\n".join(M) + "\n"


def main():
    t, themes, source = load()
    values = business_values()
    packs = {name: pack(g, t, values.get(name)) for name, g in t.groupby("theme")}
    cross = cross_theme(t)
    OUT.mkdir(exist_ok=True)
    (OUT / "evidence_packs.json").write_text(json.dumps({"source": source, "themes": packs, "across_themes": cross},
                                                       indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    (OUT / "evidence_packs.md").write_text(to_markdown(packs, cross, source), encoding="utf-8")
    print(f"Saved evidence packs for {len(packs)} themes to {OUT}")


if __name__ == "__main__":
    main()
