"""
Step 3 of the Spendstone data generator: ticket skeletons.

A "skeleton" is one row per planned ticket with everything decided EXCEPT the
words: theme, cause, date, client, user, language, channel, support agent,
handling label, tag, satisfaction score, number of messages and so on. Step 4
then asks the LLM to write the conversation that fits each skeleton.

Why decide this in code? The 8 planted findings are statistical patterns
(for example "new support agents give wrong answers about 3x more often").
Only code can guarantee the exact numbers. If the LLM chose them, the
analysis in Module 1 would have nothing reliable to discover.

What it writes:
    spendstone_world/generation_spec.csv           the ticket spec in machine form
    data_generation/tag_vocabulary.csv             the visible tag list
    data_generation/work/ticket_skeletons.csv      1,000 planned tickets (ANSWER SIDE)

How to run (from the repo root):
    python 01_code_or_coach/data_generation/03_build_ticket_skeletons.py
"""
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import config as cfg

rng = np.random.default_rng(cfg.RANDOM_SEED + 3)  # own seed, so steps don't affect each other
HERE = Path(__file__).resolve().parent
WORK_DIR = HERE / "work"


# ===========================================================================
# Loading master data
# ===========================================================================
def load_master_data():
    md = cfg.MASTER_DATA_DIR
    parse = lambda s: pd.to_datetime(s).dt.date
    clients = pd.read_csv(md / "clients.csv")
    for col in ["contract_start", "go_live_date"]:
        clients[col] = parse(clients[col])
    users = pd.read_csv(md / "users.csv")
    users["created_at"] = parse(users.created_at)
    staff = pd.read_csv(md / "staff.csv")
    staff["start_date"] = parse(staff.start_date)
    themes = pd.read_csv(md / "themes.csv")
    themes["active_from"] = parse(themes.active_from)
    content = pd.read_csv(md / "content.csv")
    content["published_date"] = parse(content.published_date)
    dates = pd.read_csv(md / "dates.csv")
    dates["date"] = parse(dates.date)
    dates = dates[dates.year == 2025].reset_index(drop=True)

    # Was the client onboarded by a consultant with under 12 months' experience?
    start = staff.set_index("staff_id").start_date
    clients["junior_onboarding"] = [
        (cs - start[c]).days < 365 for cs, c in zip(clients.contract_start, clients.onboarded_by)]
    clients["live_in_2025"] = [g.year == 2025 for g in clients.go_live_date]

    users = users.merge(clients[["client_id", "go_live_date", "accounting_system",
                                 "junior_onboarding", "live_in_2025"]], on="client_id")
    return clients, users, staff, themes, content, dates


# ===========================================================================
# Small helpers
# ===========================================================================
def split_exactly(total: int, weights: dict) -> dict:
    """Split a whole number by weights so the parts add up exactly
    (largest remainder method)."""
    keys = list(weights)
    raw = np.array([weights[k] for k in keys], float)
    raw = raw / raw.sum() * total
    parts = np.floor(raw).astype(int)
    for i in np.argsort(raw - parts)[::-1][: total - parts.sum()]:
        parts[i] += 1
    return dict(zip(keys, parts))


def pick(candidates: pd.Index, k: int, weights=None) -> pd.Index:
    """Choose k tickets from candidates without repeats; optional weights."""
    if k > len(candidates):
        raise ValueError(f"need {k} tickets but only {len(candidates)} fit the rules")
    p = None
    if weights is not None:
        w = np.asarray(weights, float)
        p = w / w.sum()
    return pd.Index(rng.choice(candidates, size=k, replace=False, p=p))


def day_weights(theme: str, days: pd.DataFrame) -> np.ndarray:
    """How likely each day is for a ticket on this theme (timing column of the spec)."""
    w = np.ones(len(days))
    w[days.is_weekend.values] *= cfg.WEEKEND_WEIGHT
    for month, factor in cfg.MONTH_WEIGHTS.get(theme, {}).items():
        w[days.month.values == month] *= factor
    if theme in cfg.HOLIDAY_SEASON_WEIGHT:
        w[days.is_holiday_season.values] *= cfg.HOLIDAY_SEASON_WEIGHT[theme]
    if theme in cfg.MONTH_END_WEIGHT:
        w[days.is_month_end_window.values] *= cfg.MONTH_END_WEIGHT[theme]
    return w


def random_time(day: date) -> datetime:
    """Office hours, 07:00 to 18:59."""
    return datetime(day.year, day.month, day.day,
                    int(rng.integers(7, 19)), int(rng.integers(0, 60)))


# ===========================================================================
# 1. One row per ticket, with theme and cause (the spec table)
# ===========================================================================
def make_rows(themes: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for theme, counts in cfg.THEME_CAUSE_COUNTS.items():
        for cause, n in zip(cfg.CAUSES, counts):
            rows += [{"theme_id": theme, "cause": cause}] * n
    t = pd.DataFrame(rows)
    t = t.sample(frac=1, random_state=cfg.RANDOM_SEED).reset_index(drop=True)

    # "Unclear" always comes with a best guess: usually the theme's main cause
    info = themes.set_index("theme_id")
    def best_guess(theme):
        main, also = info.main_cause[theme], info.sometimes_also[theme]
        if isinstance(also, str) and also and rng.random() < 0.3:
            return also
        return main
    t["best_guess_if_unclear"] = [best_guess(th) if c == "unclear" else ""
                                  for th, c in zip(t.theme_id, t.cause)]
    return t


# ===========================================================================
# 2. Language: exactly 200 German tickets, with fixed shares for DATEV and e-invoices
# ===========================================================================
def assign_language(t: pd.DataFrame) -> dict:
    sizes = t.theme_id.value_counts()
    fixed = {th: round(sizes[th] * share) for th, share in cfg.THEME_GERMAN_SHARE.items()}
    others = sizes.drop(list(fixed))
    german = {**fixed, **split_exactly(cfg.N_GERMAN - sum(fixed.values()), others.to_dict())}
    t["language"] = "en"
    for theme, n in german.items():
        t.loc[pick(t.index[t.theme_id == theme], n), "language"] = "de"
    return german


# ===========================================================================
# 3. Date, client and user, so that each ticket fits its theme's timing,
#    the client's accounting system, the user's role and language, and
#    finding 5 (Coach team tickets cluster in clients' first 90 days)
# ===========================================================================
def find_user(users, theme, language, day, extra=None):
    """A random user who could have raised this ticket on this day."""
    ok = (users.role.isin(cfg.THEME_ROLES[theme]) & (users.language == language)
          & (users.created_at <= day) & (users.go_live_date <= day))
    if theme in cfg.THEME_ACCOUNTING_SYSTEM:
        ok &= users.accounting_system == cfg.THEME_ACCOUNTING_SYSTEM[theme]
    if extra is not None:
        ok &= extra
    candidates = users[ok]
    return None if candidates.empty else candidates.iloc[rng.integers(len(candidates))]


def place_early(row, users, themes_info, dates):
    """Try to place a Coach team ticket in a 2025 client's first 90 days."""
    pool = users[users.live_in_2025]
    want_junior = rng.random() < cfg.EARLY_FROM_JUNIOR_CLIENT_SHARE
    preferred = pool[pool.junior_onboarding == want_junior]
    for candidates in (preferred, pool):
        client_ids = rng.permutation(np.asarray(candidates.client_id.unique(), dtype=object))
        for cid in client_ids:
            go_live = candidates[candidates.client_id == cid].go_live_date.iloc[0]
            start = max(go_live, themes_info.active_from[row.theme_id])
            end = min(go_live + timedelta(days=89), cfg.TICKET_YEAR_END)
            window = dates[(dates.date >= start) & (dates.date <= end)]
            if window.empty:
                continue
            w = day_weights(row.theme_id, window)
            day = window.date.iloc[rng.choice(len(window), p=w / w.sum())]
            user = find_user(users, row.theme_id, row.language, day,
                             extra=users.client_id == cid)
            if user is not None:
                return day, user
    return None


def place_normal(row, users, themes_info, dates, after_first_90_days=False):
    """Place a ticket on a day that fits its theme's timing."""
    window = dates[dates.date >= themes_info.active_from[row.theme_id]]
    w = day_weights(row.theme_id, window)
    for _ in range(50):
        day = window.date.iloc[rng.choice(len(window), p=w / w.sum())]
        extra = None
        if after_first_90_days:
            extra = users.go_live_date <= day - timedelta(days=90)
        user = find_user(users, row.theme_id, row.language, day, extra)
        if user is not None:
            return day, user
    raise RuntimeError(f"no user found for {row.theme_id} in {row.language}")


def assign_date_client_user(t, users, themes, dates):
    themes_info = themes.set_index("theme_id")
    n_coach_team = (t.cause == "coach_team").sum()
    early_target = round(cfg.COACH_TEAM_EARLY_SHARE * n_coach_team)
    placed = {}
    early_count = 0
    # Coach team tickets first, so the early ones get the clients they need
    order = list(t.index[t.cause == "coach_team"]) + list(t.index[t.cause != "coach_team"])
    for i in order:
        row = t.loc[i]
        result = None
        if row.cause == "coach_team" and early_count < early_target:
            result = place_early(row, users, themes_info, dates)
            early_count += result is not None
        if result is None:
            result = place_normal(row, users, themes_info, dates,
                                  after_first_90_days=(row.cause == "coach_team"))
        day, user = result
        placed[i] = (random_time(day), user.client_id, user.user_id, user.role)
    t["created_at"] = [placed[i][0] for i in t.index]
    t["client_id"] = [placed[i][1] for i in t.index]
    t["user_id"] = [placed[i][2] for i in t.index]
    t["user_role"] = [placed[i][3] for i in t.index]


# ===========================================================================
# 4. Handled by (bot only / bot then support agent / support agent only)
# ===========================================================================
def assign_handled_by(t):
    t["handled_by"] = ""
    totals = dict(cfg.HANDLED_BY_TOTALS)
    for theme, (n_bot, n_both, n_agent) in cfg.HANDLED_BY_OVERRIDES.items():
        idx = t.index[t.theme_id == theme]
        bot = pick(idx, n_bot, t.loc[idx, "cause"].map(cfg.BOT_ONLY_WEIGHT))
        rest = idx.difference(bot)
        # In the gap themes, the questions the bot can't answer are the coach_users ones
        w = np.where(t.loc[rest, "cause"] == "coach_users", 3.0, 1.0)
        both = pick(rest, n_both, w)
        t.loc[bot, "handled_by"] = "bot_only"
        t.loc[both, "handled_by"] = "bot_then_agent"
        t.loc[rest.difference(both), "handled_by"] = "agent_only"
        totals["bot_only"] -= n_bot
        totals["bot_then_agent"] -= n_both
        totals["agent_only"] -= n_agent

    rest = t.index[t.handled_by == ""]
    bot = pick(rest, totals["bot_only"], t.loc[rest, "cause"].map(cfg.BOT_ONLY_WEIGHT))
    rest = rest.difference(bot)
    agent = pick(rest, totals["agent_only"], t.loc[rest, "cause"].map(cfg.AGENT_ONLY_WEIGHT))
    t.loc[bot, "handled_by"] = "bot_only"
    t.loc[agent, "handled_by"] = "agent_only"
    t.loc[rest.difference(agent), "handled_by"] = "bot_then_agent"
    t["channel"] = np.where(t.handled_by == "agent_only", "email", "in_app_chat")


# ===========================================================================
# 5. Support agent: right team, already employed, German speaker for German tickets
# ===========================================================================
def experience_group(days: int) -> str:
    if days < cfg.NEW_AGENT_MAX_DAYS:
        return "0-3 months"
    return "3-12 months" if days < 365 else "12+ months"


def assign_agents(t, staff):
    agents = staff[staff.job == "support_agent"]
    t["assigned_agent_id"], t["agent_experience"] = "", ""
    for i in t.index[t.handled_by != "bot_only"]:
        day = t.at[i, "created_at"].date()
        team = "Core" if t.at[i, "theme_id"] in cfg.CORE_THEMES else "Finance & Integrations"
        ok = (agents.team == team) & (agents.start_date <= day)
        if t.at[i, "language"] == "de":
            ok &= agents.speaks_german
        pool = agents[ok]
        # Team leads give newcomers the most common topic (theme 3) more often
        new = np.array([(day - s).days < cfg.NEW_AGENT_MAX_DAYS for s in pool.start_date])
        w = np.where(new & (t.at[i, "theme_id"] == "TH03"), cfg.NEW_AGENT_TH03_ROUTING_WEIGHT, 1.0)
        chosen = pool.iloc[rng.choice(len(pool), p=w / w.sum())]
        t.at[i, "assigned_agent_id"] = chosen.staff_id
        t.at[i, "agent_experience"] = experience_group((day - chosen.start_date).days)


# ===========================================================================
# 6. Handling label: most constrained labels first, each with its own rules
# ===========================================================================
def assign_handling(t, themes, content):
    t["handling"] = ""
    has_agent = t.handled_by != "bot_only"
    has_bot = t.handled_by != "agent_only"
    free = lambda: t.handling == ""
    published = content.set_index("content_id").published_date
    article_date = themes.set_index("theme_id").content_id.map(published)
    article_live = np.array([isinstance(d, date) and d <= c.date()
                             for d, c in zip(t.theme_id.map(article_date), t.created_at)])

    # Bot couldn't answer: needs a handover; most cases in the gap themes (finding 2)
    n = cfg.HANDLING_TOTALS["bot_couldnt_answer"]
    base = (t.handled_by == "bot_then_agent") & (t.cause == "coach_users")
    gap = pick(t.index[base & t.theme_id.isin(cfg.GAP_THEMES)], cfg.BOT_COULDNT_ANSWER_IN_GAP_THEMES)
    other = pick(t.index[base & ~t.theme_id.isin(cfg.GAP_THEMES) & article_live],
                 n - len(gap))
    t.loc[gap.union(other), "handling"] = "bot_couldnt_answer"

    # Wrong answer by support agent: new agents about 3x as often, mostly on theme 3 (finding 6)
    n = cfg.HANDLING_TOTALS["wrong_answer_agent"]
    pool = has_agent & free()
    new = pool & (t.agent_experience == "0-3 months")
    old = pool & ~new
    rate = n / (cfg.NEW_AGENT_WRONG_ANSWER_MULTIPLIER * new.sum() + old.sum())
    n_new = round(cfg.NEW_AGENT_WRONG_ANSWER_MULTIPLIER * rate * new.sum())
    new_th03 = t.index[new & (t.theme_id == "TH03")]
    n_th03 = min(round(cfg.NEW_AGENT_WRONG_ANSWER_TH03_SHARE * n_new), len(new_th03))
    chosen = pick(new_th03, n_th03)
    chosen = chosen.union(pick(t.index[new].difference(new_th03), n_new - n_th03))
    chosen = chosen.union(pick(t.index[old], n - n_new))
    t.loc[chosen, "handling"] = "wrong_answer_agent"

    # Unnecessary escalation: about 60% in theme 3 (finding 7); never for real bugs
    n = cfg.HANDLING_TOTALS["unnecessary_escalation"]
    not_code = t.cause.isin(["coach_users", "coach_team", "other"])
    th03 = pick(t.index[has_agent & free() & not_code & (t.theme_id == "TH03")],
                cfg.UNNECESSARY_ESCALATIONS_IN_TH03)
    t.loc[th03, "handling"] = "unnecessary_escalation"
    rest = pick(t.index[has_agent & free() & not_code & (t.theme_id != "TH03")],
                n - len(th03))
    t.loc[rest, "handling"] = "unnecessary_escalation"

    # Wrong answer by bot: the bot was involved; more likely where it had an article to misuse
    n = cfg.HANDLING_TOTALS["wrong_answer_bot"]
    idx = t.index[has_bot & free() & (t.cause != "unclear")]
    t.loc[pick(idx, n, np.where(article_live[idx], 2.0, 1.0)), "handling"] = "wrong_answer_bot"

    # Too many back-and-forths: a support agent was involved
    n = cfg.HANDLING_TOTALS["too_many_back_and_forths"]
    t.loc[pick(t.index[has_agent & free()], n), "handling"] = "too_many_back_and_forths"

    t.loc[free(), "handling"] = "handled_well"
    t["article_live"] = article_live


# ===========================================================================
# 7. Ticket details: escalation, reopening, satisfaction, effort, length, timing
# ===========================================================================
CSAT_MEAN = {"handled_well": 4.3, "bot_couldnt_answer": 3.1, "wrong_answer_agent": 2.2,
             "wrong_answer_bot": 2.6, "too_many_back_and_forths": 2.7,
             "unnecessary_escalation": 3.0}
CSAT_RESPONSE_RATE = 0.45


def assign_details(t):
    n = len(t)
    agent = (t.handled_by != "bot_only").values
    h = t.handling.values

    # Escalation to engineering: unnecessary ones close as "works as designed";
    # most real bugs handled by a support agent are escalated and confirmed
    ue = h == "unnecessary_escalation"
    bug = agent & (t.cause.values == "code") & ~ue & (rng.random(n) < 0.7)
    t["escalated"] = np.where(ue | bug, "yes", "no")
    t["jira_resolution"] = np.select([ue, bug], ["works_as_designed", "bug_confirmed"], "")

    p_reopen = np.select([h == "wrong_answer_agent", h == "too_many_back_and_forths"], [0.5, 0.2], 0.03)
    t["reopened"] = np.where(rng.random(n) < p_reopen, "yes", "no")

    # Satisfaction 1-5, often left empty. Theme 5 is clearly lower (finding 1)
    mean = t.handling.map(CSAT_MEAN).values.copy()
    mean -= np.where(t.theme_id.values == "TH05", 0.9, 0)
    mean -= np.where(t.cause.values == "code", 0.4, 0)
    score = np.clip(np.round(rng.normal(mean, 0.8)), 1, 5).astype(int)
    t["csat"] = pd.array(np.where(rng.random(n) < CSAT_RESPONSE_RATE, score, 0), dtype="Int64")
    t.loc[t.csat == 0, "csat"] = pd.NA

    # Support agent minutes (0 when the bot solved it alone)
    factor = (np.select([h == "too_many_back_and_forths", ue, h == "wrong_answer_agent"], [2.2, 1.8, 1.6], 1.0)
              * np.where(t.theme_id.isin(["TH07", "TH08"]), 1.5, 1.0)
              * np.where(t.cause == "code", 1.3, 1.0))
    minutes = rng.lognormal(np.log(12), 0.5, n) * factor
    t["handle_minutes"] = np.where(agent, np.round(minutes).astype(int), 0)

    # Planned number of messages (customer + bot + support agent)
    bot_part = np.where(t.handled_by.values == "agent_only", 0, rng.integers(2, 5, n))
    agent_part = np.select(
        [~agent, h == "too_many_back_and_forths",
         np.isin(h, ["wrong_answer_agent", "unnecessary_escalation"]), h == "wrong_answer_bot"],
        [0, rng.integers(8, 11, n), rng.integers(4, 7, n), rng.integers(3, 5, n)],
        rng.integers(3, 6, n))
    t["n_messages"] = np.where(agent, bot_part + agent_part, rng.integers(3, 6, n))

    # Time to solve
    hours = np.select(
        [~agent, t.handled_by.values == "agent_only"],
        [rng.uniform(0.05, 0.3, n), rng.lognormal(np.log(20), 0.6, n)],
        rng.lognormal(np.log(4), 0.8, n))
    hours += np.where(t.escalated == "yes", rng.uniform(72, 240, n), 0)
    hours += np.where(h == "too_many_back_and_forths", rng.uniform(24, 72, n), 0)
    hours += np.where(t.reopened == "yes", rng.uniform(24, 72, n), 0)
    t["solved_at"] = [c + timedelta(hours=float(x)) for c, x in zip(t.created_at, hours)]


# ===========================================================================
# 8. Which help article the bot cites (if any)
# ===========================================================================
NEAREST_GENERAL_ARTICLE = {"TH04": "C015", "TH15": "C020"}


def assign_citation(t, themes):
    article = themes.set_index("theme_id").content_id
    cited = []
    for r in t.itertuples():
        if r.handled_by == "agent_only" or r.cause == "unclear":
            cited.append("")
        elif r.handling == "bot_couldnt_answer" and r.theme_id in NEAREST_GENERAL_ARTICLE:
            # The bot finds only a nearby general article, which doesn't answer the question
            cited.append(NEAREST_GENERAL_ARTICLE[r.theme_id] if rng.random() < 0.5 else "")
        elif r.handling == "wrong_answer_bot" and rng.random() < 0.3:
            cited.append(rng.choice([f"C{i:03d}" for i in range(13, 26)]))  # wrong article
        elif r.article_live:
            cited.append(article[r.theme_id])
        else:
            cited.append("")
    t["content_id_cited"] = cited


# ===========================================================================
# 9. Messiness: tricky tickets, visible tags, fake personal details
# ===========================================================================
THEME_TAG = {"TH01": "e-invoice", "TH02": "invoice-data", "TH03": "matching-block",
             "TH04": "approval-stuck", "TH05": "approval-rules", "TH06": "approval-routing",
             "TH07": "datev-export", "TH08": "sap-sync", "TH09": "portal-login",
             "TH10": "bank-details", "TH11": "free-text-request", "TH12": "billing",
             "TH13": "duplicate-invoice", "TH14": "permissions", "TH15": "payment-question"}
GENERIC_TAGS = ["how-to", "bug", "setup", "urgent", "other"]


def assign_mess(t, themes):
    main = themes.set_index("theme_id").main_cause

    # Tricky: not the Unclear ones; boundary cases are more often the theme's minority causes
    idx = t.index[t.cause != "unclear"]
    w = np.where(t.loc[idx, "cause"] != t.loc[idx, "theme_id"].map(main), 3.0, 1.0)
    tricky = pick(idx, cfg.N_TRICKY, w)
    t["is_tricky"] = t.index.isin(tricky)
    t["tricky_type"] = ""
    t.loc[tricky, "tricky_type"] = rng.choice(
        ["two_problems", "misleading_wording", "boundary_case"], size=len(tricky))

    # Visible tags: exact wrong and missing counts; worst in themes 3 and 13 (finding 8)
    t["tag_status"] = "correct"
    wrong_left, missing_left = cfg.TAGS_WRONG_TOTAL, cfg.TAGS_MISSING_TOTAL
    for theme, (n_wrong, n_missing) in cfg.TAGS_BAD_BY_THEME.items():
        idx = t.index[t.theme_id == theme]
        bad = pick(idx, n_wrong + n_missing)
        t.loc[bad[:n_wrong], "tag_status"] = "wrong"
        t.loc[bad[n_wrong:], "tag_status"] = "missing"
        wrong_left -= n_wrong
        missing_left -= n_missing
    idx = t.index[~t.theme_id.isin(list(cfg.TAGS_BAD_BY_THEME))]
    bad = pick(idx, wrong_left + missing_left)
    t.loc[bad[:wrong_left], "tag_status"] = "wrong"
    t.loc[bad[wrong_left:], "tag_status"] = "missing"

    module = themes.set_index("theme_id").module
    tags = []
    for r in t.itertuples():
        if r.tag_status == "missing":
            tags.append("")
            continue
        if r.tag_status == "correct":
            main_tag = THEME_TAG[r.theme_id]
        else:  # a plausible mistake: another theme of the same module, or a generic tag
            same_module = [THEME_TAG[th] for th in THEME_TAG
                           if th != r.theme_id and module[th] == module[r.theme_id]]
            options = same_module if (same_module and rng.random() < 0.6) else GENERIC_TAGS
            main_tag = rng.choice(options)
        extra = ""
        if rng.random() < 0.10:
            extra = "urgent"
        elif r.cause == "code" and rng.random() < 0.25:
            extra = "bug"
        elif r.cause == "coach_users" and rng.random() < 0.20:
            extra = "how-to"
        tags.append(", ".join([main_tag] + ([extra] if extra and extra != main_tag else [])))
    t["visible_tags"] = tags

    # Fake personal details for the redaction test; IBANs mostly in bank-detail tickets
    pii = pick(t.index, cfg.N_FAKE_PII, np.where(t.theme_id == "TH10", 3.0, 1.0))
    t["has_fake_pii"] = t.index.isin(pii)
    t["pii_type"] = ""
    for i in pii:
        if t.at[i, "theme_id"] == "TH10" and rng.random() < 0.7:
            t.at[i, "pii_type"] = "iban"
        else:
            t.at[i, "pii_type"] = rng.choice(["name", "email", "phone", "iban"], p=[0.4, 0.3, 0.2, 0.1])


# ===========================================================================
# 10. Which planted finding each ticket supports (for the step 6 check)
# ===========================================================================
def label_findings(t, clients):
    go_live = clients.set_index("client_id").go_live_date
    days_live = [(c.date() - go_live[cid]).days for c, cid in zip(t.created_at, t.client_id)]
    t["client_days_live"] = days_live
    rules = {
        "F1": (t.theme_id == "TH05") & (t.cause == "coach_users"),
        "F2": (t.handling == "bot_couldnt_answer") & t.theme_id.isin(cfg.GAP_THEMES),
        "F3": (t.theme_id == "TH01") & (t.cause == "code"),
        "F4": (t.theme_id == "TH08") & t.cause.isin(["code", "coach_team"]),
        "F5": (t.cause == "coach_team") & (t.client_days_live < 90),
        "F6": (t.handling == "wrong_answer_agent") & (t.agent_experience == "0-3 months"),
        "F7": (t.handling == "unnecessary_escalation") & (t.theme_id == "TH03"),
        "F8": (t.tag_status != "correct") & t.theme_id.isin(["TH03", "TH13"]),
    }
    t["planted_findings"] = [";".join(f for f, m in rules.items() if m[i]) for i in t.index]


# ===========================================================================
# 11. Files: generation spec, tag vocabulary, skeletons
# ===========================================================================
def write_generation_spec(themes, german):
    rows = []
    info = themes.set_index("theme_id")
    for theme, counts in cfg.THEME_CAUSE_COUNTS.items():
        for cause, n in zip(cfg.CAUSES, counts):
            if n:
                hb = cfg.HANDLED_BY_OVERRIDES.get(theme)
                tags = cfg.TAGS_BAD_BY_THEME.get(theme)
                rows.append({
                    "theme_id": theme, "cause": cause, "n_tickets": n,
                    "active_from": info.active_from[theme], "timing": info.timing[theme],
                    "theme_german_tickets": german[theme],
                    "theme_handled_by_override": "" if hb is None else
                        f"bot_only={hb[0]};bot_then_agent={hb[1]};agent_only={hb[2]}",
                    "theme_tags_wrong_missing": "" if tags is None else f"wrong={tags[0]};missing={tags[1]}",
                })
    pd.DataFrame(rows).to_csv(cfg.WORLD_DIR / "generation_spec.csv", index=False)


def write_tag_vocabulary(themes):
    name = themes.set_index("theme_id").theme_name
    rows = [{"tag": tag, "type": "theme", "correct_for_theme": th, "meaning": name[th]}
            for th, tag in THEME_TAG.items()]
    meanings = {"how-to": "Customer asks how to do something", "bug": "Agent suspects a bug",
                "setup": "Configuration question", "urgent": "Customer marked it urgent",
                "other": "Doesn't fit another tag"}
    rows += [{"tag": g, "type": "generic", "correct_for_theme": "", "meaning": meanings[g]}
             for g in GENERIC_TAGS]
    pd.DataFrame(rows).to_csv(HERE / "tag_vocabulary.csv", index=False)


COLUMNS = ["ticket_id", "theme_id", "cause", "best_guess_if_unclear", "handling",
           "handled_by", "channel", "language", "client_id", "user_id", "user_role",
           "created_at", "solved_at", "assigned_agent_id", "agent_experience",
           "escalated", "jira_resolution", "reopened", "csat", "handle_minutes",
           "n_messages", "content_id_cited", "is_tricky", "tricky_type", "tag_status",
           "visible_tags", "has_fake_pii", "pii_type", "client_days_live", "planted_findings"]


# ===========================================================================
# 12. Checks: totals match the spec, and every planted finding is visible
# ===========================================================================
def check(t, german):
    # Totals
    for theme, counts in cfg.THEME_CAUSE_COUNTS.items():
        for cause, n in zip(cfg.CAUSES, counts):
            assert ((t.theme_id == theme) & (t.cause == cause)).sum() == n, (theme, cause)
    assert t.handled_by.value_counts().to_dict() == cfg.HANDLED_BY_TOTALS
    assert t.handling.value_counts().to_dict() == cfg.HANDLING_TOTALS
    assert (t.language == "de").sum() == cfg.N_GERMAN
    assert t.tag_status.value_counts().to_dict() == {
        "correct": 1000 - cfg.TAGS_WRONG_TOTAL - cfg.TAGS_MISSING_TOTAL,
        "wrong": cfg.TAGS_WRONG_TOTAL, "missing": cfg.TAGS_MISSING_TOTAL}
    assert t.is_tricky.sum() == cfg.N_TRICKY and t.has_fake_pii.sum() == cfg.N_FAKE_PII

    # Consistency rules
    agent = t.handled_by != "bot_only"
    assert not (t.handling.isin(["wrong_answer_agent", "unnecessary_escalation",
                                 "too_many_back_and_forths"]) & ~agent).any()
    assert not ((t.handled_by == "agent_only") & t.handling.isin(
        ["wrong_answer_bot", "bot_couldnt_answer"])).any()
    assert (t[t.handling == "bot_couldnt_answer"].handled_by == "bot_then_agent").all()
    assert (t[t.cause == "unclear"].best_guess_if_unclear != "").all()
    assert (t[t.theme_id == "TH01"].created_at.dt.date >= cfg.RELEASE_E_INVOICE).all()
    assert (t[t.theme_id == "TH05"].created_at.dt.date >= cfg.RELEASE_APPROVAL_EDITOR).all()
    assert (t[t.theme_id == "TH08"].created_at.dt.date >= cfg.RELEASE_SAP_CONNECTOR).all()
    assert (t.client_days_live >= 0).all()
    # Visible tags agree with tag_status: correct = the theme's tag comes first
    first_tag = t.visible_tags.fillna("").str.split(",").str[0].str.strip()
    expected = t.theme_id.map(THEME_TAG)
    assert (first_tag[t.tag_status == "correct"] == expected[t.tag_status == "correct"]).all()
    assert (first_tag[t.tag_status == "wrong"] != expected[t.tag_status == "wrong"]).all()
    assert (first_tag[t.tag_status == "missing"] == "").all()

    # Planted findings, measured the way the analysis will measure them
    print("All totals and rules match the spec.\n\nPlanted findings:")
    th05 = t[t.theme_id == "TH05"].csat.mean()
    print(f"  F1 theme 5 satisfaction {th05:.2f} vs {t[t.theme_id != 'TH05'].csat.mean():.2f} for the rest")
    bca = t[t.handling == "bot_couldnt_answer"]
    share = bca.theme_id.isin(cfg.GAP_THEMES).mean()
    print(f"  F2 'bot couldn't answer' in themes 4 and 15: {share:.0%}")
    assert share > 0.5
    th01 = t[t.theme_id == "TH01"]
    print(f"  F3 theme 1: {(th01.cause == 'code').sum()} of {len(th01)} are Code, none before March")
    th08 = t[t.theme_id == "TH08"]
    print(f"  F4 theme 8: {(th08.cause == 'code').sum()} Code + {(th08.cause == 'coach_team').sum()} Coach team")
    ct = t[t.cause == "coach_team"]
    early = ct[ct.client_days_live < 90]
    rest = t[t.cause != "coach_team"]
    junior = early.client_id.map(clients_junior).mean()
    print(f"  F5 Coach team tickets in clients' first 90 days: {len(early) / len(ct):.0%} "
          f"(other tickets: {(rest.client_days_live < 90).mean():.0%}); "
          f"{junior:.0%} of them from clients onboarded by consultants under 12 months")
    assert 0.65 <= len(early) / len(ct) <= 0.75 and junior > 0.5
    ag = t[agent]
    rates = ag.groupby("agent_experience").handling.apply(lambda s: (s == "wrong_answer_agent").mean())
    ratio = rates["0-3 months"] / ag[ag.agent_experience != "0-3 months"].handling.eq("wrong_answer_agent").mean()
    new_wrong = ag[(ag.agent_experience == "0-3 months") & (ag.handling == "wrong_answer_agent")]
    print(f"  F6 wrong-answer rate by experience: " +
          ", ".join(f"{k} {v:.0%}" for k, v in rates.items()) +
          f" -> new agents {ratio:.1f}x; {(new_wrong.theme_id == 'TH03').mean():.0%} of theirs on theme 3"
          f" (n = {(ag.agent_experience == '0-3 months').sum()} new-agent tickets)")
    assert 2.3 <= ratio <= 3.7 and (new_wrong.theme_id == "TH03").mean() > 0.5
    ue = t[t.handling == "unnecessary_escalation"]
    print(f"  F7 unnecessary escalations in theme 3: {(ue.theme_id == 'TH03').mean():.0%}")
    bad = t.tag_status != "correct"
    print(f"  F8 wrong or missing tags: {bad.mean():.0%} overall, theme 3 "
          f"{bad[t.theme_id == 'TH03'].mean():.0%}, theme 13 {bad[t.theme_id == 'TH13'].mean():.0%}")

    print(f"\nPlanned messages: {t.n_messages.sum():,} (data model expects about 6,000)")
    print("German share by theme 7 / theme 1 / rest: "
          f"{german['TH07'] / 55:.0%} / {german['TH01'] / 120:.0%} / "
          f"{(t[~t.theme_id.isin(['TH07', 'TH01'])].language == 'de').mean():.0%}")
    load = t[agent].assigned_agent_id.value_counts().sort_index()
    print("Tickets per support agent:", ", ".join(f"{k} {v}" for k, v in load.items()))


# ===========================================================================
# Run everything and save
# ===========================================================================
clients_junior = None


def main():
    global clients_junior
    clients, users, staff, themes, content, dates = load_master_data()
    clients_junior = clients.set_index("client_id").junior_onboarding

    t = make_rows(themes)
    german = assign_language(t)
    assign_date_client_user(t, users, themes, dates)
    assign_handled_by(t)
    assign_agents(t, staff)
    assign_handling(t, themes, content)
    assign_details(t)
    assign_citation(t, themes)
    assign_mess(t, themes)
    label_findings(t, clients)

    # Ticket IDs in date order, like a real ticketing system
    t = t.sort_values("created_at").reset_index(drop=True)
    t["ticket_id"] = [f"T{i:05d}" for i in range(1, len(t) + 1)]
    t = t[COLUMNS]

    check(t, german)

    WORK_DIR.mkdir(exist_ok=True)
    t.to_csv(WORK_DIR / "ticket_skeletons.csv", index=False, date_format="%Y-%m-%d %H:%M")
    write_generation_spec(themes, german)
    write_tag_vocabulary(themes)
    print(f"\nSaved {len(t)} skeletons, generation_spec.csv and tag_vocabulary.csv")


if __name__ == "__main__":
    main()
