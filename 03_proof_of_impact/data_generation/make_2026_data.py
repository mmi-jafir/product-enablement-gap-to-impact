"""
Module 3 data generator: April-June 2026 ("after"), from spec_after.md.

What it does, in plain words:
  1. Counts the real April-June 2025 tickets per theme in Module 1's ticket
     skeletons (the baseline).
  2. Sets the exact number of 2026 tickets per theme:
         2025 count x 0.88 (clients bought less in 2026) x fix effect
  3. Builds each 2026 ticket. The numbers that carry the findings are set
     exactly (handling labels, bot resolution, training waves). Everything
     else (satisfaction, minutes, tags, ...) is copied from a similar 2025
     ticket of the same theme, so 2026 looks like 2025 where nothing changed.
  4. Builds the usage data: purchase activity, substitute adoption with the
     randomised nudge pilot, article views, training and quiz completions.
  5. Writes everything to 03_proof_of_impact/data/ in the shared formats.

No API calls: Module 3 needs structured fields only, so no ticket texts are
written (messages carry a short placeholder). Same seed as Module 1.

How to run (from the repo root):
    python 03_proof_of_impact/data_generation/make_2026_data.py
"""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "01_code_or_coach" / "data_generation"))
import config as cfg  # Module 1 settings: seed, roles, teams, master data folder

OUT = REPO / "03_proof_of_impact" / "data"
SKELETONS = REPO / "01_code_or_coach" / "data_generation" / "work" / "ticket_skeletons.csv"

# ---------------------------------------------------------------------------
# Settings from spec_after.md (one place, so a reviewer sees every assumption)
# ---------------------------------------------------------------------------
GENERAL_FACTOR = 0.88                      # clients bought about 12% less in 2026
FIX_EFFECT = {"TH04": 0.55, "TH03": 0.85}  # the real effect of the new content
CONTROL_THEMES = ["TH02", "TH06", "TH07", "TH09", "TH10", "TH11", "TH12", "TH13", "TH14", "TH15"]
TH01_FACTOR = 0.60                         # e-invoice launch spike is over
TH05_BASE_MONTHS, TH08_BASE_MONTHS = [7, 8, 9], [10, 11, 12]   # their first normal quarter

PUBLISHED = {"C027": date(2026, 2, 16), "C028": date(2026, 2, 16), "C029": date(2026, 2, 16), "C026": date(2026, 3, 2)}
NEW_ARTICLE = {"TH04": "C026", "TH03": "C027"}
CITATION_SHARE = 0.70                      # bot chats on a fixed theme that cite the new article

# Fixed themes: exact channel, bot and handling numbers (spec sections 3 and 4)
TH04_PLAN = {"email": 0, "bot_only": 5, "bot_then_agent": 3, "bot_couldnt_answer": 1}      # 5/8 chats = 62.5%
TH03_PLAN = {"email": 8, "bot_only": 6, "bot_then_agent": 11, "bot_couldnt_answer": 2,     # 6/17 chats = 35%
             "unnecessary_escalation": {"untrained": 1, "trained": 1},
             "too_many_back_and_forths": 1}
WRONG_ANSWER_RATE = {"untrained": 0.25, "trained": 0.08}

# Training waves (Finance & Integrations agents, same experience mix in both)
WAVES = {"ST01": 1, "ST04": 1, "ST05": 1, "ST02": 2, "ST03": 2, "ST06": 2}
TRAINED_ON = {1: date(2026, 3, 9), 2: date(2026, 5, 25)}

# Substitute adoption among approvers, April-June (spec section 5)
ADOPTION_2025 = 0.10
ADOPTION_2026 = {"A": 0.40, "B": 0.25}     # A = article + weekly nudge from 4 May, B = article only
NUDGE_START = {"A": date(2026, 5, 4), "B": date(2026, 7, 6)}
VIEW_SHARE = {"C026": 0.15, "C027": 0.10}  # share of target users who open the new article

rng = np.random.default_rng(cfg.RANDOM_SEED)


def experience_group(days):
    """Same rule as Module 1 (03_build_ticket_skeletons.py)."""
    if days < cfg.NEW_AGENT_MAX_DAYS:
        return "0-3 months"
    return "3-12 months" if days < 365 else "12+ months"


def load():
    md = cfg.MASTER_DATA_DIR
    sk = pd.read_csv(SKELETONS, keep_default_na=False)
    sk["created"] = pd.to_datetime(sk.created_at)
    users = pd.read_csv(md / "users.csv", parse_dates=["created_at"])
    staff = pd.read_csv(md / "staff.csv", parse_dates=["start_date"])
    return sk, users, staff, pd.read_csv(md / "clients.csv"), pd.read_csv(md / "dates.csv", parse_dates=["date"])


# ===========================================================================
# 1-2. How many 2026 tickets per theme
# ===========================================================================
def target_counts(sk):
    q2 = sk[(sk.created >= "2025-04-01") & (sk.created < "2025-07-01")]
    base = q2.theme_id.value_counts()
    counts = {th: round(base[th] * GENERAL_FACTOR) for th in CONTROL_THEMES}
    for th, effect in FIX_EFFECT.items():
        counts[th] = round(base[th] * GENERAL_FACTOR * effect)
    counts["TH01"] = round(base["TH01"] * TH01_FACTOR)
    for th, months in [("TH05", TH05_BASE_MONTHS), ("TH08", TH08_BASE_MONTHS)]:
        monthly = (sk[(sk.theme_id == th) & (sk.created.dt.month.isin(months))].shape[0]) / 3
        counts[th] = round(monthly * 3 * GENERAL_FACTOR)
    return dict(sorted(counts.items())), base


# ===========================================================================
# 3. Building the tickets
# ===========================================================================
def ticket_days(theme, n, dates):
    """Working days get the weight, weekends almost none; DATEV themes peak at month-end."""
    d = dates[dates.period == "impact"].copy()
    w = np.where(d.is_weekend, cfg.WEEKEND_WEIGHT, 1.0) * np.where(d.is_de_public_holiday, 0.3, 1.0)
    if theme in cfg.MONTH_END_WEIGHT:
        w = w * np.where(d.is_month_end_window, cfg.MONTH_END_WEIGHT[theme], 1.0)
    days = rng.choice(d.date.values, size=n, p=w / w.sum())
    times = [pd.Timestamp(x) + pd.Timedelta(minutes=int(rng.integers(7 * 60, 18 * 60))) for x in days]
    return sorted(times)


def pick_user(theme, when, users, clients):
    roles = cfg.THEME_ROLES[theme]
    ok = users.role.isin(roles) & (users.created_at <= when)
    if theme in cfg.THEME_ACCOUNTING_SYSTEM:
        allowed = clients.client_id[clients.accounting_system == cfg.THEME_ACCOUNTING_SYSTEM[theme]]
        ok &= users.client_id.isin(allowed)
    return users[ok].iloc[rng.integers(ok.sum())]


def donor(sk, theme, handled_by, months=None):
    """A similar 2025 ticket to copy the unremarkable details from."""
    pool = sk[(sk.theme_id == theme) & (sk.handled_by == handled_by)]
    if months:
        pool = pool[pool.created.dt.month.isin(months)] if (pool.created.dt.month.isin(months)).any() else pool
    if pool.empty:
        pool = sk[sk.theme_id == theme]
    return pool.iloc[rng.integers(len(pool))]


def handled_by_plan(theme, n, sk, counts_months):
    """Fixed themes follow the exact plan; all others copy the 2025 mix of their theme."""
    if theme == "TH04":
        p = TH04_PLAN
        return ["bot_only"] * p["bot_only"] + ["bot_then_agent"] * p["bot_then_agent"]
    if theme == "TH03":
        p = TH03_PLAN
        return ["agent_only"] * p["email"] + ["bot_only"] * p["bot_only"] + ["bot_then_agent"] * p["bot_then_agent"]
    pool = sk[sk.theme_id == theme]
    if counts_months:
        pool = pool[pool.created.dt.month.isin(counts_months)]
    return list(pool.handled_by.sample(n, replace=len(pool) < n, random_state=int(rng.integers(1e9))))


def build_tickets(sk, users, staff, clients, dates, counts):
    agents = staff[staff.job == "support_agent"]
    rows = []
    for theme, n in counts.items():
        months = {"TH05": TH05_BASE_MONTHS, "TH08": TH08_BASE_MONTHS}.get(theme, [4, 5, 6])
        hb = handled_by_plan(theme, n, sk, months if theme not in FIX_EFFECT else None)
        assert len(hb) == n, (theme, len(hb), n)
        rng.shuffle(hb)
        for when, handled in zip(ticket_days(theme, n, dates), hb):
            u = pick_user(theme, when, users, clients)
            d = donor(sk, theme, handled, months)
            rows.append({
                "theme_id": theme, "created": when, "handled_by": handled,
                "channel": "email" if handled == "agent_only" else "in_app_chat",
                "client_id": u.client_id, "user_id": u.user_id, "user_role": u.role, "language": u.language,
                "cause": d.cause, "best_guess_if_unclear": d.best_guess_if_unclear, "handling": d.handling,
                "duration": pd.to_datetime(d.solved_at) - pd.to_datetime(d.created_at),
                "escalated": d.escalated, "jira_resolution": d.jira_resolution, "reopened": d.reopened,
                "csat": d.csat, "handle_minutes": d.handle_minutes, "n_messages": int(d.n_messages),
                "tags": d.visible_tags, "content_id_cited": d.content_id_cited,
            })
    t = pd.DataFrame(rows).sort_values("created").reset_index(drop=True)
    t["ticket_id"] = [f"T{1001 + i:05d}" for i in range(len(t))]
    t["solved"] = t.created + t.duration

    # --- Support agents (same team rules as Module 1; German tickets need a German speaker)
    t["assigned_agent_id"], t["agent_experience"] = "", ""
    fi_turn = 0
    for i in t.index[t.handled_by != "bot_only"]:
        day = t.at[i, "created"].date()
        team = "Core" if t.at[i, "theme_id"] in cfg.CORE_THEMES else "Finance & Integrations"
        pool = agents[(agents.team == team) & (agents.start_date.dt.date <= day)]
        if t.at[i, "language"] == "de":
            pool = pool[pool.speaks_german]
        if t.at[i, "theme_id"] == "TH03":
            # Alternate the two training waves, so both get a similar share of matching tickets
            wave_pool = pool[pool.staff_id.map(WAVES) == 1 + fi_turn % 2]
            pool, fi_turn = (wave_pool if len(wave_pool) else pool), fi_turn + 1
        chosen = pool.iloc[rng.integers(len(pool))]
        t.at[i, "assigned_agent_id"] = chosen.staff_id
        t.at[i, "agent_experience"] = experience_group((day - chosen.start_date.date()).days)

    # --- Fixed themes: exact handling labels (spec sections 3 and 4)
    def trained(i):
        wave = WAVES.get(t.at[i, "assigned_agent_id"])
        return wave is not None and t.at[i, "created"].date() >= TRAINED_ON[wave]

    for theme in FIX_EFFECT:
        idx = t.index[t.theme_id == theme]
        # Start from "handled well"; real bug reports keep their confirmed escalation
        t.loc[idx, "handling"] = "handled_well"
        old_esc = idx[t.loc[idx, "jira_resolution"] == "works_as_designed"]
        t.loc[old_esc, ["escalated", "jira_resolution"]] = ["no", ""]
        bta = list(t.index[(t.theme_id == theme) & (t.handled_by == "bot_then_agent")])
        plan = TH04_PLAN if theme == "TH04" else TH03_PLAN
        for i in rng.choice(bta, plan["bot_couldnt_answer"], replace=False):
            t.at[i, "handling"] = "bot_couldnt_answer"
    agent_th03 = t.index[(t.theme_id == "TH03") & (t.handled_by != "bot_only")]
    for status in ["untrained", "trained"]:
        pool = [i for i in agent_th03 if (trained(i) == (status == "trained")) and t.at[i, "handling"] == "handled_well"]
        n_wrong = round(len(pool) * WRONG_ANSWER_RATE[status])
        wrong = list(rng.choice(pool, n_wrong, replace=False)) if n_wrong else []
        t.loc[wrong, "handling"] = "wrong_answer_agent"
        rest = [i for i in pool if i not in wrong and t.at[i, "cause"] != "code"]  # a "works as designed" escalation can't be a bug
        esc = list(rng.choice(rest, TH03_PLAN["unnecessary_escalation"][status], replace=False))
        t.loc[esc, ["handling", "escalated", "jira_resolution"]] = ["unnecessary_escalation", "yes", "works_as_designed"]
    left = [i for i in agent_th03 if t.at[i, "handling"] == "handled_well"]
    t.loc[rng.choice(left, TH03_PLAN["too_many_back_and_forths"], replace=False), "handling"] = "too_many_back_and_forths"

    # --- Citations: bot chats on fixed themes cite the new article, once it is published
    for theme, cid in NEW_ARTICLE.items():
        idx = t.index[(t.theme_id == theme) & (t.handled_by != "agent_only")]
        t.loc[idx, "content_id_cited"] = ""
        cite = rng.choice(idx, round(len(idx) * CITATION_SHARE), replace=False)
        t.loc[cite, "content_id_cited"] = cid
    t.loc[t.handled_by == "agent_only", "content_id_cited"] = ""
    return t


def build_messages(t):
    """Placeholder messages: the right senders, times and citations, no real text."""
    pattern = {"bot_only": ["customer", "bot", "customer"],
               "bot_then_agent": ["customer", "bot", "customer", "agent", "customer"],
               "agent_only": ["customer", "agent"]}
    rows, mid = [], 1
    for r in t.itertuples():
        senders = pattern[r.handled_by]
        extra = max(0, min(r.n_messages, 12) - len(senders))
        senders = senders + ["agent" if r.handled_by != "bot_only" and k % 2 == 0 else "customer" for k in range(extra)]
        span = (r.solved - r.created).total_seconds()
        for seq, s in enumerate(senders, start=1):
            when = r.created + timedelta(seconds=span * (seq - 1) / max(1, len(senders) - 1))
            rows.append({"message_id": f"M{900000 + mid}", "ticket_id": r.ticket_id, "sequence": seq, "sender_type": s,
                         "staff_id": r.assigned_agent_id if s == "agent" else "",
                         "sent_at": when.strftime("%Y-%m-%dT%H:%M:%S"),
                         "text": "[Synthetic Module 3 ticket: message text not generated]",
                         "content_id_cited": r.content_id_cited if (s == "bot" and seq == 2) else "",
                         "n_redacted": 0})
            mid += 1
    return pd.DataFrame(rows)


# ===========================================================================
# 4. Usage and learning data
# ===========================================================================
def build_usage(users, staff, clients):
    # Randomised nudge pilot: half of the clients (group A) get weekly reminders from 4 May
    ids = clients.client_id.to_numpy().copy()
    rng.shuffle(ids)
    pilot = pd.DataFrame({"client_id": sorted(ids[:60]), "nudge_group": "A"})
    pilot = pd.concat([pilot, pd.DataFrame({"client_id": sorted(ids[60:]), "nudge_group": "B"})])
    pilot["nudge_start"] = pilot.nudge_group.map(lambda g: NUDGE_START[g].isoformat())
    group = pilot.set_index("client_id").nudge_group

    usage, events = [], []
    months = {2025: ["2025-04-01", "2025-05-01", "2025-06-01"], 2026: ["2026-04-01", "2026-05-01", "2026-06-01"]}

    # Purchase activity: requesters and approvers, 12% lower in 2026 (the general drop)
    active = users[(users.user_type == "client_staff") & users.role.isin(["requester", "approver"])]
    level = rng.gamma(2.0, 3.0, len(active))
    for year, factor in [(2025, 1.0), (2026, GENERAL_FACTOR)]:
        for m in months[year]:
            n = rng.poisson(level * factor)
            usage += [{"user_id": u, "month": m, "feature": "purchase_requests", "times_used": int(k)}
                      for u, k in zip(active.user_id, n) if k > 0]

    # Substitute adoption among approvers: exact shares per year and group
    approvers = users[(users.role == "approver") & (users.created_at < "2025-04-01")].copy()
    approvers["group"] = approvers.client_id.map(group)
    set_on = {}
    pick = approvers.sample(round(len(approvers) * ADOPTION_2025), random_state=int(rng.integers(1e9)))
    for u in pick.user_id:
        set_on[(u, 2025)] = date(2025, 4, 1) + timedelta(days=int(rng.integers(0, 91)))
    for g, share in ADOPTION_2026.items():
        grp = approvers[approvers.group == g]
        chosen = grp.sample(round(len(grp) * share), random_state=int(rng.integers(1e9)))
        base_n = round(len(grp) * ADOPTION_2026["B"])     # would have set it without a nudge
        for k, u in enumerate(chosen.user_id):
            if k < base_n:
                set_on[(u, 2026)] = date(2026, 4, 1) + timedelta(days=int(rng.integers(0, 91)))
            else:                                          # set it after a nudge
                set_on[(u, 2026)] = NUDGE_START["A"] + timedelta(days=int(rng.integers(0, 57)))
    for (u, year), d in set_on.items():
        usage.append({"user_id": u, "month": d.strftime("%Y-%m-01"), "feature": "substitute", "times_used": 1})

    # Weekly nudges (group A): every Monday from 4 May to all approvers there (including newer ones)
    # until they have set a substitute. Same rule as the n8n nudge workflow.
    all_appr = users[users.role == "approver"].assign(group=lambda d: d.client_id.map(group))
    day = NUDGE_START["A"]
    while day <= date(2026, 6, 29):
        for u in all_appr[(all_appr.group == "A") & (all_appr.created_at.dt.date <= day)].user_id:
            if not (set_on.get((u, 2026)) and set_on[(u, 2026)] <= day):
                events.append({"event_date": day, "person_type": "user", "person_id": u, "content_id": "C026",
                               "event_type": "nudge_received", "score": ""})
        day += timedelta(days=7)

    # Article views of the new content, from publication to 30 June
    for cid, roles in [("C026", ["approver", "requester"]), ("C027", ["ap_clerk"])]:
        target = users[(users.user_type == "client_staff") & users.role.isin(roles)]
        viewers = target.sample(round(len(target) * VIEW_SHARE[cid]), random_state=int(rng.integers(1e9)))
        span = (date(2026, 6, 30) - PUBLISHED[cid]).days
        for u in viewers.user_id:
            events.append({"event_date": PUBLISHED[cid] + timedelta(days=int(rng.integers(0, span + 1))),
                           "person_type": "user", "person_id": u, "content_id": cid, "event_type": "article_view", "score": ""})

    # Training and quiz: the six Finance & Integrations agents, in two waves
    for agent, wave in WAVES.items():
        start = TRAINED_ON[wave]
        d1 = start + timedelta(days=int(rng.integers(0, 4)))
        events.append({"event_date": d1, "person_type": "staff", "person_id": agent, "content_id": "C029",
                       "event_type": "training_completed", "score": ""})
        events.append({"event_date": d1 + timedelta(days=1), "person_type": "staff", "person_id": agent, "content_id": "C028",
                       "event_type": "quiz_completed", "score": int(rng.choice([4, 5], p=[0.3, 0.7]))})

    # Weekly nudges to agents not yet trained, from 4 May, until they complete the training
    trained_on = {e["person_id"]: e["event_date"] for e in events if e["event_type"] == "training_completed"}
    day = NUDGE_START["A"]
    while day <= date(2026, 6, 29):
        for agent in WAVES:
            if trained_on[agent] > day:
                events.append({"event_date": day, "person_type": "staff", "person_id": agent, "content_id": "C029",
                               "event_type": "nudge_received", "score": ""})
        day += timedelta(days=7)

    ev = pd.DataFrame(events).sort_values(["event_date", "person_id"]).reset_index(drop=True)
    ev.insert(0, "event_id", [f"E{i + 1:06d}" for i in range(len(ev))])
    # Daily product log: the day each approver set a substitute (the n8n nudge workflow reads this)
    subs = pd.DataFrame([{"user_id": u, "set_on": d} for (u, y), d in sorted(set_on.items(), key=lambda x: (x[1], x[0][0]))])
    return pd.DataFrame(usage), ev, pilot, subs


# ===========================================================================
# 5. Write the tables
# ===========================================================================
def main():
    sk, users, staff, clients, dates = load()
    counts, base = target_counts(sk)
    t26 = build_tickets(sk, users, staff, clients, dates, counts)
    msgs = build_messages(t26)
    usage, events, pilot, subs = build_usage(users, staff, clients)

    # 2025 tickets in the same structured format, from Module 1's skeletons
    t25 = sk.rename(columns={"visible_tags": "tags"}).copy()
    t25["created"], t25["solved"] = t25.created, pd.to_datetime(t25.solved_at)
    t25["period"], t26["period"] = "diagnose_2025", "impact_2026"

    cols = ["ticket_id", "client_id", "user_id", "created_at", "solved_at", "channel", "language", "handled_by",
            "assigned_agent_id", "tags", "escalated", "jira_resolution", "reopened", "csat", "handle_minutes", "period"]
    key_cols = ["ticket_id", "theme_id", "cause", "best_guess_if_unclear", "handling"]
    both = pd.concat([t25, t26], ignore_index=True)
    both["created_at"] = both.created.dt.strftime("%Y-%m-%dT%H:%M:%S")
    both["solved_at"] = both.solved.dt.strftime("%Y-%m-%dT%H:%M:%S")

    OUT.mkdir(parents=True, exist_ok=True)
    both[cols].to_csv(OUT / "tickets.csv", index=False)
    both[key_cols].to_csv(OUT / "answer_key.csv", index=False)
    msgs.to_csv(OUT / "messages_2026.csv", index=False)
    usage.to_csv(OUT / "monthly_usage.csv", index=False)
    events.to_csv(OUT / "learning_events.csv", index=False)
    pilot.to_csv(OUT / "nudge_pilot.csv", index=False)
    subs.to_csv(OUT / "substitute_set_events.csv", index=False)

    print(f"2026 tickets: {len(t26)} (April-June 2025: {int(base.sum())})")
    print("Per theme:", ", ".join(f"{k} {v}" for k, v in counts.items()))
    print(f"Written to {OUT}: tickets.csv ({len(both)} rows, 2025 + 2026), answer_key.csv, messages_2026.csv "
          f"({len(msgs)}), monthly_usage.csv ({len(usage)}), learning_events.csv ({len(events)}), nudge_pilot.csv")


if __name__ == "__main__":
    main()
