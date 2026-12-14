"""
Step 6 of the Spendstone data generator: validate the finished dataset.

The last quality gate before Module 1's analysis starts. It checks the data
the way a sceptical reviewer would:

  Every ticket  - visible export and answer key match one to one
                - messages are in time order, inside the ticket's open period
                - email tickets have no bot; chat tickets start with the bot
                - each conversation is in the ticket's language
                - no placeholder is left; every fake personal detail sits
                  exactly where the PII record says, and nowhere else
                - every inserted IBAN has valid check digits
  Whole dataset - totals match the ticket spec, and all 8 planted findings
  (full run)      are visible, recalculated from the finished export plus
                  the answer key, NOT from the step 3 plan

Writes a short report: validation_report.md (or sample/sample_validation_report.md).

How to run (from the repo root):
    python 01_code_or_coach/data_generation/06_validate_dataset.py
    python 01_code_or_coach/data_generation/06_validate_dataset.py --sample
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

import config as cfg

HERE = Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
STOPWORDS = {"en": {"the", "and", "is", "to", "you", "i"},
             "de": {"der", "die", "und", "ist", "sie", "ich"}}
PATTERNS = {"email": r"[\w.+-]+@[\w-]+\.[a-z]{2,}",
            "iban": r"\b[A-Z]{2}\d{2}(?: ?[0-9]{4}){3,}(?: ?[0-9]{1,4})?\b",
            "phone": r"\+\d{2} \d{2,3} \d{7}"}


def iban_is_valid(value):
    s = value.replace(" ", "")
    numeric = "".join(str(int(ch, 36)) for ch in s[4:] + s[:4])
    return int(numeric) % 97 == 1


def ts(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S")


# ===========================================================================
# Per-ticket checks
# ===========================================================================
def check_tickets(export, answer_key, pii_truth):
    problems = []
    ids = [t["external_id"] for t in export["tickets"]]
    if sorted(ids) != sorted(answer_key.ticket_id):
        problems.append("export and answer key don't contain the same tickets")
    pii_where = {(r.ticket_id, r.message_sequence): r for r in pii_truth.itertuples()}

    for t in export["tickets"]:
        tid, comments = t["external_id"], t["comments"]
        times = [ts(c["created_at"]) for c in comments]
        if times != sorted(times) or times[0] != ts(t["created_at"]) or times[-1] > ts(t["solved_at"]):
            problems.append(f"{tid}: message times out of order or outside the ticket's open period")
        roles = [c["author_role"] for c in comments]
        if t["via"]["channel"] == "email" and "bot" in roles:
            problems.append(f"{tid}: email ticket with a bot message")
        if t["via"]["channel"] == "chat" and roles[1:2] != ["bot"]:
            problems.append(f"{tid}: chat ticket where the bot doesn't answer first")
        if ("agent" in roles) != (t["assignee_id"] is not None):
            problems.append(f"{tid}: assignee doesn't match who answered")

        text = " ".join(c["body"] for c in comments).lower()
        words = re.findall(r"[a-zäöüß]+", text)
        lang = t["custom_fields"]["requester_locale"]
        own = sum(w in STOPWORDS[lang] for w in words)
        other = sum(w in STOPWORDS["de" if lang == "en" else "en"] for w in words)
        if own <= other:
            problems.append(f"{tid}: conversation not in {lang}")

        for seq, c in enumerate(comments, start=1):
            if "[[" in c["body"]:
                problems.append(f"{tid}: placeholder left in message {seq}")
            planned = pii_where.get((tid, seq))
            if planned is not None and planned.value not in c["body"]:
                problems.append(f"{tid}: planned {planned.pii_type} missing from message {seq}")
            for kind, pattern in PATTERNS.items():
                for found in re.findall(pattern, c["body"]):
                    if planned is None or found.strip() not in planned.value:
                        problems.append(f"{tid}: unplanned {kind} '{found}' in message {seq}")

    for r in pii_truth[pii_truth.pii_type == "iban"].itertuples():
        if not iban_is_valid(r.value):
            problems.append(f"{r.ticket_id}: inserted IBAN has invalid check digits")
    planned_pii = set(answer_key[answer_key.has_fake_pii].ticket_id)
    if set(pii_truth.ticket_id) != planned_pii:
        problems.append("tickets with fake personal details don't match the answer key")
    return problems


# ===========================================================================
# Whole-dataset checks: the planted findings, recalculated from the final data
# ===========================================================================
def findings(export, answer_key):
    clients = pd.read_csv(cfg.MASTER_DATA_DIR / "clients.csv", parse_dates=["go_live_date", "contract_start"])
    staff = pd.read_csv(cfg.MASTER_DATA_DIR / "staff.csv", parse_dates=["start_date"]).set_index("staff_id")
    tags = pd.read_csv(HERE / "tag_vocabulary.csv").dropna(subset=["correct_for_theme"])
    correct_tag = tags.set_index("correct_for_theme").tag

    rows = [{"ticket_id": t["external_id"], "created": ts(t["created_at"]),
             "client_id": t["organization_id"], "agent": t["assignee_id"],
             "csat": t["satisfaction_score"], "first_tag": (t["tags"] or [""])[0]}
            for t in export["tickets"]]
    d = pd.DataFrame(rows).merge(answer_key, on="ticket_id")
    go_live = clients.set_index("client_id").go_live_date
    d["days_live"] = (d.created - d.client_id.map(go_live)).dt.days
    d["agent_days"] = [(c - staff.start_date[a]).days if isinstance(a, str) else None for c, a in zip(d.created, d.agent)]

    r = {}
    r["F1 Theme 5 satisfaction vs rest"] = (
        f"{d[d.theme_id == 'TH05'].csat.mean():.2f} vs {d[d.theme_id != 'TH05'].csat.mean():.2f}",
        d[d.theme_id == "TH05"].csat.mean() < d[d.theme_id != "TH05"].csat.mean() - 0.3)
    bca = d[d.handling == "bot_couldnt_answer"]
    share = bca.theme_id.isin(["TH04", "TH15"]).mean()
    r["F2 'Bot couldn't answer' in themes 4 and 15"] = (f"{share:.0%}", share > 0.5)
    th01 = d[d.theme_id == "TH01"]
    r["F3 Theme 1 tickets that are Code"] = (f"{(th01.cause == 'code').sum()} of {len(th01)}",
                                             (th01.cause == "code").mean() > 0.6)
    th08 = d[d.theme_id == "TH08"]
    r["F4 Theme 8: Code + Coach team"] = (
        f"{(th08.cause == 'code').sum()} + {(th08.cause == 'coach_team').sum()}",
        (th08.cause == "code").sum() > 0 and (th08.cause == "coach_team").sum() > 0)
    ct = d[d.cause == "coach_team"]
    early = (ct.days_live < 90).mean()
    r["F5 Coach team tickets in clients' first 90 days"] = (
        f"{early:.0%} (other tickets: {(d[d.cause != 'coach_team'].days_live < 90).mean():.0%})", early > 0.6)
    ag = d[d.agent.notna()]
    new = ag.agent_days < cfg.NEW_AGENT_MAX_DAYS
    rate_new = (ag[new].handling == "wrong_answer_agent").mean()
    rate_old = (ag[~new].handling == "wrong_answer_agent").mean()
    r["F6 Wrong answers: new agents vs others"] = (
        f"{rate_new:.0%} vs {rate_old:.0%} ({rate_new / rate_old:.1f}x, n = {new.sum()} new-agent tickets)",
        rate_new / rate_old > 2)
    ue = d[d.handling == "unnecessary_escalation"]
    r["F7 Unnecessary escalations in theme 3"] = (f"{(ue.theme_id == 'TH03').mean():.0%}",
                                                 (ue.theme_id == "TH03").mean() > 0.5)
    bad = d.first_tag != d.theme_id.map(correct_tag)
    r["F8 Wrong or missing tags (all / theme 3 / theme 13)"] = (
        f"{bad.mean():.0%} / {bad[d.theme_id == 'TH03'].mean():.0%} / {bad[d.theme_id == 'TH13'].mean():.0%}",
        bad[d.theme_id.isin(["TH03", "TH13"])].mean() > bad.mean())
    return r


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="check the 10-ticket worked sample")
    args = parser.parse_args()
    if args.sample:
        folder = HERE / "sample"
        export = json.loads((folder / "sample_zendesk_export.json").read_text(encoding="utf-8"))
        answer_key = pd.read_csv(folder / "sample_answer_key.csv", keep_default_na=False)
        pii_truth = pd.read_csv(folder / "sample_pii_truth.csv")
        report_path = folder / "sample_validation_report.md"
    else:
        export = json.loads((MODULE_DIR / "data" / "raw" / "zendesk_export.json").read_text(encoding="utf-8"))
        answer_key = pd.read_csv(MODULE_DIR / "data" / "answer_key" / "answer_key.csv", keep_default_na=False)
        pii_truth = pd.read_csv(MODULE_DIR / "data" / "answer_key" / "pii_truth.csv")
        report_path = HERE / "validation_report.md"
    answer_key["has_fake_pii"] = answer_key.has_fake_pii.astype(str) == "True"

    problems = check_tickets(export, answer_key, pii_truth)
    n = len(export["tickets"])
    lines = ["# Dataset validation report", "",
             f"Checked {n} tickets and {sum(len(t['comments']) for t in export['tickets'])} messages.", "",
             "## Per-ticket checks", "",
             "All passed." if not problems else f"{len(problems)} problem(s):"]
    lines += [f"- {p}" for p in problems]

    if not args.sample:
        counts_ok = n == sum(sum(c) for c in cfg.THEME_CAUSE_COUNTS.values())
        lines += ["", "## Totals", "", f"Tickets: {n} ({'matches' if counts_ok else 'DOES NOT match'} the spec)"]
        lines += ["", "## Planted findings (recalculated from the finished data)", "",
                  "| Finding | Result | Visible? |", "|---|---|---|"]
        for name, (value, ok) in findings(export, answer_key).items():
            lines.append(f"| {name} | {value} | {'✅' if ok else '❌'} |")
            problems += [] if ok else [f"{name} not visible"]
    else:
        lines += ["", "*Sample mode: the totals and planted findings are only checked on the full dataset.*"]

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
