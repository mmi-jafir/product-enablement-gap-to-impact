"""
Step 5 of the Spendstone data generator: assemble the final data.

Takes the planned tickets (step 3) and their conversations (step 4) and
produces what a real company would actually hand over, kept strictly apart
from the hidden truth:

  VISIBLE (what the analysis gets)
    data/raw/zendesk_export.json   Zendesk-style ticket export: tickets with
                                   their comments, tags, channel, satisfaction

  HIDDEN (answer side, never shown to the AI)
    data/answer_key/answer_key.csv   the true theme, cause and handling label
    data/answer_key/pii_truth.csv    every fake personal detail inserted, and
                                     where, so the redaction step can be scored

It also replaces the [[NAME]], [[EMAIL]], [[PHONE]] and [[IBAN]] placeholders
with made-up values. Emails use reserved example domains; IBANs use bank codes
that no real bank has.

How to run (from the repo root):
    python 01_code_or_coach/data_generation/05_assemble_tables.py           all 1,000 tickets
    python 01_code_or_coach/data_generation/05_assemble_tables.py --sample  the 10-ticket worked sample
"""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import config as cfg

HERE = Path(__file__).resolve().parent
MODULE_DIR = HERE.parent

FIRST_NAMES = ["Anna", "Lukas", "Julia", "Felix", "Sarah", "Jonas", "Laura", "Tobias",
               "Katharina", "Stefan", "Miriam", "Florian", "Sophie", "Matthias", "Lena",
               "Daniel", "Hannah", "Markus", "Elif", "Mehmet", "Nina", "Patrick", "Claudia", "Reto",
               # Less common names the redactor's name list doesn't contain, so the
               # redaction test isn't scored on names it already knows
               "Gesine", "Ruedi", "Dragana", "Ilka", "Vreni", "Kjell", "Aylin", "Bojan"]
LAST_NAMES = ["Becker", "Huber", "Wagner", "Brunner", "Hoffmann", "Gruber", "Keller", "Schulz",
              "Steiner", "Wolf", "Moser", "Frei", "Neumann", "Yilmaz", "Lehmann", "Bauer",
              "Graf", "Vogel", "Hartmann", "Schmid"]
EXAMPLE_DOMAINS = ["example.com", "example.org", "example.net"]   # reserved, never real
PHONE_PREFIX = {"DE": "+49", "AT": "+43", "CH": "+41"}


# ===========================================================================
# Made-up personal details
# ===========================================================================
def iban(country, rng):
    """A correctly formed IBAN (valid check digits) with a bank code starting
    with 999, which no real bank uses. Grouped in fours, as people write it."""
    lengths = {"DE": (8, 10), "AT": (5, 11), "CH": (5, 12)}   # bank code, account
    bank_len, acct_len = lengths[country]
    bank = "999" + "".join(str(d) for d in rng.integers(0, 10, bank_len - 3))
    account = "".join(str(d) for d in rng.integers(0, 10, acct_len))
    bban = bank + account
    # Check digits: move the country code to the end, letters to numbers, mod 97
    numeric = "".join(str(int(ch, 36)) for ch in bban + country + "00")
    check = 98 - int(numeric) % 97
    raw = f"{country}{check:02d}{bban}"
    return " ".join(raw[i:i + 4] for i in range(0, len(raw), 4))


def fake_value(pii_type, country, rng):
    first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
    if pii_type == "name":
        return f"{first} {last}"
    if pii_type == "email":
        return f"{first.lower()}.{last.lower()}@{rng.choice(EXAMPLE_DOMAINS)}"
    if pii_type == "phone":
        area = rng.integers(20, 990)
        number = "".join(str(d) for d in rng.integers(0, 10, 7))
        return f"{PHONE_PREFIX[country]} {area} {number}"
    return iban(country, rng)


# ===========================================================================
# Message times: customers and agents take minutes to hours, the bot seconds
# ===========================================================================
def message_times(created, solved, senders, rng):
    total = (solved - created).total_seconds()
    weights = np.array([0.0] + [0.002 if s == "bot" else rng.uniform(0.5, 1.5) for s in senders[1:]])
    gaps = weights / weights.sum() * total if weights.sum() else weights
    gaps = np.maximum(gaps, [0] + [8] * (len(senders) - 1))   # at least a few seconds apart
    if gaps.sum() > total:                                    # still fit inside the open period
        gaps = gaps * total / gaps.sum()
    return [created + timedelta(seconds=int(s)) for s in np.cumsum(gaps)]


# ===========================================================================
# Building the export
# ===========================================================================
def build(skeletons, conversations, clients):
    country = clients.set_index("client_id").country
    tickets, answer_key, pii_truth = [], [], []
    comment_id = 1
    for number, conv in enumerate(conversations, start=1):
        t = skeletons.loc[conv["ticket_id"]]
        rng = np.random.default_rng(int(t.ticket_id[1:]) + 500)
        created = datetime.strptime(t.created_at, "%Y-%m-%d %H:%M")
        solved = datetime.strptime(t.solved_at, "%Y-%m-%d %H:%M")
        senders = [m["sender"] for m in conv["messages"]]
        times = message_times(created, solved, senders, rng)

        comments, cited = [], False
        for seq, (m, when) in enumerate(zip(conv["messages"], times), start=1):
            body = m["text"]
            if t.has_fake_pii and t.pii_type and f"[[{t.pii_type.upper()}]]" in body:
                value = fake_value(t.pii_type, country[t.client_id], rng)
                body = body.replace(f"[[{t.pii_type.upper()}]]", value)
                pii_truth.append({"ticket_id": t.ticket_id, "message_sequence": seq,
                                  "pii_type": t.pii_type, "value": value})
            author = {"customer": t.user_id, "bot": "bot", "agent": t.assigned_agent_id}[m["sender"]]
            metadata = {}
            if m["sender"] == "bot" and t.content_id_cited and not cited:
                metadata["help_article_id"] = t.content_id_cited   # the article the bot answered from
                cited = True
            comments.append({
                "id": comment_id, "author_role": {"customer": "end-user"}.get(m["sender"], m["sender"]),
                "author_id": author, "created_at": when.strftime("%Y-%m-%dT%H:%M:%S"),
                "body": body, "public": True, "metadata": metadata})
            comment_id += 1

        tickets.append({
            "id": number,
            "external_id": t.ticket_id,
            "created_at": created.strftime("%Y-%m-%dT%H:%M:%S"),
            "solved_at": solved.strftime("%Y-%m-%dT%H:%M:%S"),
            "status": "solved",
            "via": {"channel": "chat" if t.channel == "in_app_chat" else "email"},
            "requester_id": t.user_id,
            "organization_id": t.client_id,
            "assignee_id": t.assigned_agent_id or None,
            "tags": [x.strip() for x in t.visible_tags.split(",") if x.strip()],
            "satisfaction_score": None if t.csat == "" else int(float(t.csat)),
            "custom_fields": {
                "requester_locale": t.language,
                "jira_issue_status": t.jira_resolution or None,
                "agent_work_minutes": int(t.handle_minutes) or None,
            },
            "metric_set": {"reopens": 1 if t.reopened == "yes" else 0},
            "comments": comments,
        })
        answer_key.append({c: t[c] for c in [
            "ticket_id", "theme_id", "cause", "best_guess_if_unclear", "handling", "is_tricky",
            "tricky_type", "tag_status", "has_fake_pii", "pii_type", "planted_findings"]})

    export = {"export_info": {
        "description": "Zendesk-style ticket export (simplified). Synthetic data for the fictional company Spendstone.",
        "timezone": "Europe/Berlin, local time", "ticket_count": len(tickets)},
        "tickets": tickets}
    return export, pd.DataFrame(answer_key), pd.DataFrame(pii_truth)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="use the 10-ticket worked sample")
    args = parser.parse_args()

    skeletons = pd.read_csv(HERE / "work" / "ticket_skeletons.csv",
                            keep_default_na=False).set_index("ticket_id", drop=False)
    clients = pd.read_csv(cfg.MASTER_DATA_DIR / "clients.csv")
    if args.sample:
        source = HERE / "sample" / "sample_conversations.jsonl"
        raw_dir = key_dir = HERE / "sample"
        prefix = "sample_"
    else:
        source = HERE / "work" / "conversations.jsonl"
        raw_dir, key_dir = MODULE_DIR / "data" / "raw", MODULE_DIR / "data" / "answer_key"
        prefix = ""
    if not source.exists():
        raise SystemExit(f"{source} not found. Run step 4 first (see RUN_STEP4.md), or use --sample.")

    conversations = [json.loads(l) for l in source.read_text(encoding="utf-8").splitlines() if l]
    conversations.sort(key=lambda c: c["ticket_id"])
    if not args.sample and len(conversations) != len(skeletons):
        raise SystemExit(f"Only {len(conversations)} of {len(skeletons)} conversations exist. "
                         "Run step 4 again to finish them.")

    export, answer_key, pii_truth = build(skeletons, conversations, clients)

    raw_dir.mkdir(parents=True, exist_ok=True)
    key_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / f"{prefix}zendesk_export.json").write_text(
        json.dumps(export, ensure_ascii=False, indent=1), encoding="utf-8")
    answer_key.to_csv(key_dir / f"{prefix}answer_key.csv", index=False)
    pii_truth.to_csv(key_dir / f"{prefix}pii_truth.csv", index=False)
    n_comments = sum(len(t["comments"]) for t in export["tickets"])
    print(f"Built {len(export['tickets'])} tickets with {n_comments} messages; "
          f"inserted {len(pii_truth)} fake personal details.")
    print(f"Visible export: {raw_dir / (prefix + 'zendesk_export.json')}")
    print(f"Hidden answer key and PII record: {key_dir}")


if __name__ == "__main__":
    main()
