"""
Checks the Module 3 data against spec_after.md, using only the output tables
(as the SQL analysis will). Prints each planted finding and stops with an
error if a number or a data rule is off.

How to run (from the repo root):
    python 03_proof_of_impact/data_generation/check_2026_data.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
D = REPO / "03_proof_of_impact" / "data"
MD = REPO / "spendstone_world" / "master_data"
CONTROL = ["TH02", "TH06", "TH07", "TH09", "TH10", "TH11", "TH12", "TH13", "TH14", "TH15"]
problems = []


def check(ok, message):
    print(("  OK    " if ok else "  FAIL  ") + message)
    if not ok:
        problems.append(message)


t = pd.read_csv(D / "tickets.csv", keep_default_na=False, parse_dates=["created_at", "solved_at"])
t = t.merge(pd.read_csv(D / "answer_key.csv", keep_default_na=False), on="ticket_id")
ev = pd.read_csv(D / "learning_events.csv", keep_default_na=False, parse_dates=["event_date"])
usage = pd.read_csv(D / "monthly_usage.csv")
pilot = pd.read_csv(D / "nudge_pilot.csv")
users, staff = pd.read_csv(MD / "users.csv"), pd.read_csv(MD / "staff.csv")

q = {2025: t[(t.created_at >= "2025-04-01") & (t.created_at < "2025-07-01")],
     2026: t[(t.created_at >= "2026-04-01") & (t.created_at < "2026-07-01")]}
n = {y: q[y].theme_id.value_counts() for y in q}
bot_rate = lambda d: (d.handled_by == "bot_only").sum() / max(1, (d.channel == "in_app_chat").sum())

print("\n1. Ticket volumes: naive vs fair (vs control themes)")
control_change = n[2026][CONTROL].sum() / n[2025][CONTROL].sum()
print(f"  Control themes: {n[2025][CONTROL].sum()} -> {n[2026][CONTROL].sum()} ({control_change - 1:+.0%}), the general drop")
for th, fair_target in [("TH04", -0.45), ("TH03", -0.15)]:
    naive = n[2026][th] / n[2025][th] - 1
    fair = (n[2026][th] / n[2025][th]) / control_change - 1
    print(f"  {th}: {n[2025][th]} -> {n[2026][th]}   naive {naive:+.0%}   fair {fair:+.0%}")
    check(abs(fair - fair_target) <= 0.03 and naive < fair, f"{th} fair change near {fair_target:+.0%}, naive overstates it")

print("\n2. Bot and handling")
for th, b25, b26 in [("TH04", 0.20, 0.60), ("TH03", 0.25, 0.35)]:
    r25, r26 = bot_rate(q[2025][q[2025].theme_id == th]), bot_rate(q[2026][q[2026].theme_id == th])
    print(f"  {th} bot resolution (bot-only / chats): {r25:.0%} -> {r26:.0%}")
    check(abs(r25 - b25) < 0.02 and abs(r26 - b26) < 0.04, f"{th} bot resolution {b25:.0%} -> about {b26:.0%}")
th4 = {y: (q[y][q[y].theme_id == "TH04"].handling == "bot_couldnt_answer").sum() for y in q}
check(th4 == {2025: 7, 2026: 1}, f"TH04 'bot couldn't answer' 7 -> 1 (got {th4[2025]} -> {th4[2026]})")
esc = {y: (q[y][q[y].theme_id == "TH03"].handling == "unnecessary_escalation").sum() for y in q}
check(esc == {2025: 7, 2026: 2}, f"TH03 unnecessary escalations 7 -> 2 (got {esc[2025]} -> {esc[2026]})")
c_r = (bot_rate(q[2025][q[2025].theme_id.isin(CONTROL)]), bot_rate(q[2026][q[2026].theme_id.isin(CONTROL)]))
print(f"  Control bot resolution: {c_r[0]:.0%} -> {c_r[1]:.0%} (should stay roughly the same)")
check(abs(c_r[1] - c_r[0]) < 0.10, "control bot resolution roughly unchanged")

print("\n3. Training waves (theme 3, agent-handled, 1 April - 24 May 2026)")
trained_on = ev[ev.event_type == "training_completed"].set_index("person_id").event_date
w = q[2026][(q[2026].theme_id == "TH03") & (q[2026].handled_by != "bot_only") & (q[2026].created_at < "2026-05-25")].copy()
w["trained"] = [r.created_at >= trained_on.get(r.assigned_agent_id, pd.Timestamp.max) for r in w.itertuples()]
for status, g in w.groupby("trained"):
    print(f"  {'trained' if status else 'not yet trained'}: {len(g)} tickets, "
          f"{(g.handling == 'wrong_answer_agent').sum()} wrong answers, {(g.handling == 'unnecessary_escalation').sum()} unnecessary escalations")
check(w.groupby("trained").size().min() <= 8, "each group has only a handful of tickets (finding 4: too small to prove)")
check(trained_on.loc[["ST01", "ST04", "ST05"]].max() < pd.Timestamp("2026-04-01") <= trained_on.loc[["ST02", "ST03", "ST06"]].min(),
      "wave 1 trained in March, wave 2 after the window")

print("\n4. Substitute adoption (approvers who set one in April-June)")
appr = users[(users.role == "approver") & (users.created_at < "2025-04-01")].merge(pilot, on="client_id")
sub = usage[usage.feature == "substitute"]
for year, months in [(2025, "2025-0"), (2026, "2026-0")]:
    done = set(sub[sub.month.str.startswith(months)].user_id)
    rates = appr.assign(done=appr.user_id.isin(done)).groupby("nudge_group").done.mean() if year == 2026 \
        else pd.Series({"all": appr.user_id.isin(done).mean()})
    print(f"  {year}: " + ", ".join(f"{k} {v:.0%}" for k, v in rates.items()))
check(abs(rates["A"] - 0.40) < 0.02 and abs(rates["B"] - 0.25) < 0.02, "2026: group A about 40%, group B about 25% (nudge effect +15 points)")
pr = usage[usage.feature == "purchase_requests"]
ratio = pr[pr.month.str.startswith("2026")].times_used.sum() / pr[pr.month.str.startswith("2025")].times_used.sum()
check(abs(ratio - 0.88) < 0.03, f"purchase activity 2026 vs 2025: {ratio:.2f} (the general drop)")

print("\n5. Data rules")
t26 = q[2026]
check(len(t26) == (t.period == "impact_2026").sum(), "every 2026 ticket falls in April-June 2026")
check((t.solved_at >= t.created_at).all(), "no ticket is solved before it is created")
check(t26.user_id.isin(users.user_id).all() and t26.assigned_agent_id.replace("", "ST01").isin(staff.staff_id).all(), "all user and agent IDs exist in the master data")
german_agents = set(staff[staff.speaks_german].staff_id)
de_agent = t26[(t26.language == "de") & (t26.assigned_agent_id != "")]
check(de_agent.assigned_agent_id.isin(german_agents).all(), "German tickets go to German-speaking agents")
check(((t26.channel == "email") == (t26.handled_by == "agent_only")).all(), "email tickets are agent-only, chats start with the bot")
nudged = ev[ev.event_type == "nudge_received"].merge(users[["user_id", "client_id"]], left_on="person_id", right_on="user_id").merge(pilot, on="client_id")
check((nudged.nudge_group == "A").all() and (nudged.event_date >= "2026-05-04").all(), "nudges only to group A, from 4 May")

print("\nAll checks passed." if not problems else f"\n{len(problems)} check(s) failed.")
raise SystemExit(1 if problems else 0)
