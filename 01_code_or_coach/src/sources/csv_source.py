"""
Adapter for a simple CSV export with one row per message.

Many help desks and forums can export this format. Required columns:
    ticket_id, sent_at, sender (customer / bot / agent), text
Optional columns are used when present; anything missing stays empty:
    created_at, channel, language, tags, client_id, user_id, staff_id
If there's no language column, a simple word count decides between
English and German.
"""
import re

import pandas as pd

from ..standard_format import MESSAGE_COLUMNS, TICKET_COLUMNS, handled_by

STOPWORDS = {"en": {"the", "and", "is", "to", "you", "i"},
             "de": {"der", "die", "und", "ist", "sie", "ich"}}


def guess_language(text: str) -> str:
    words = re.findall(r"[a-zäöüß]+", text.lower())
    de = sum(w in STOPWORDS["de"] for w in words)
    en = sum(w in STOPWORDS["en"] for w in words)
    return "de" if de > en else "en"


def load(path):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    for col in ["ticket_id", "sent_at", "sender", "text"]:
        if col not in raw:
            raise ValueError(f"CSV needs a '{col}' column")
    raw = raw.sort_values(["ticket_id", "sent_at"], kind="stable")
    optional = lambda row, col: row[col] if col in row and row[col] != "" else None

    tickets, messages = [], []
    for tid, group in raw.groupby("ticket_id", sort=False):
        first = group.iloc[0]
        text = " ".join(group.text)
        tickets.append({
            "ticket_id": tid,
            "client_id": optional(first, "client_id"),
            "user_id": optional(first, "user_id"),
            "created_at": optional(first, "created_at") or first.sent_at,
            "solved_at": group.sent_at.iloc[-1],
            "channel": optional(first, "channel"),
            "language": optional(first, "language") or guess_language(text),
            "handled_by": handled_by(set(group.sender)),
            "assigned_agent_id": None,
            "tags": optional(first, "tags") or "",
            "escalated": None, "jira_resolution": None, "reopened": None,
            "csat": None, "handle_minutes": None,
        })
        for seq, row in enumerate(group.itertuples(), start=1):
            messages.append({
                "message_id": f"{tid}-{seq:02d}", "ticket_id": tid, "sequence": seq,
                "sender_type": row.sender, "staff_id": getattr(row, "staff_id", None) or None,
                "sent_at": row.sent_at, "text": row.text, "content_id_cited": None,
            })
    return (pd.DataFrame(tickets, columns=TICKET_COLUMNS),
            pd.DataFrame(messages, columns=MESSAGE_COLUMNS))
