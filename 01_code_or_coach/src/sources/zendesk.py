"""
Adapter for a Zendesk-style JSON export (tickets with their comments).

Fields that Zendesk doesn't store directly are worked out:
  - handled_by: from who wrote comments (bot, agent or both)
  - escalated:  yes if the ticket is linked to a Jira issue
  - language:   the requester's locale
"""
import json
from pathlib import Path

import pandas as pd

from ..standard_format import MESSAGE_COLUMNS, TICKET_COLUMNS, handled_by

CHANNEL = {"chat": "in_app_chat", "email": "email"}
ROLE = {"end-user": "customer", "bot": "bot", "agent": "agent"}


def load(path):
    export = json.loads(Path(path).read_text(encoding="utf-8"))
    tickets, messages = [], []
    for t in export["tickets"]:
        tid = t["external_id"] or f"Z{t['id']:05d}"
        fields = t.get("custom_fields", {})
        senders = {ROLE[c["author_role"]] for c in t["comments"]}
        tickets.append({
            "ticket_id": tid,
            "client_id": t.get("organization_id"),
            "user_id": t.get("requester_id"),
            "created_at": t["created_at"],
            "solved_at": t.get("solved_at"),
            "channel": CHANNEL.get(t["via"]["channel"], t["via"]["channel"]),
            "language": fields.get("requester_locale"),
            "handled_by": handled_by(senders),
            "assigned_agent_id": t.get("assignee_id"),
            "tags": ", ".join(t.get("tags", [])),
            "escalated": "yes" if fields.get("jira_issue_status") else "no",
            "jira_resolution": fields.get("jira_issue_status"),
            "reopened": "yes" if t.get("metric_set", {}).get("reopens", 0) else "no",
            "csat": t.get("satisfaction_score"),
            "handle_minutes": fields.get("agent_work_minutes") or 0,
        })
        for seq, c in enumerate(t["comments"], start=1):
            role = ROLE[c["author_role"]]
            messages.append({
                "message_id": f"M{c['id']:06d}",
                "ticket_id": tid,
                "sequence": seq,
                "sender_type": role,
                "staff_id": c["author_id"] if role == "agent" else None,
                "sent_at": c["created_at"],
                "text": c["body"],
                "content_id_cited": c.get("metadata", {}).get("help_article_id"),
            })
    tickets = pd.DataFrame(tickets, columns=TICKET_COLUMNS)
    tickets["csat"] = tickets.csat.astype("Int64")
    return tickets, pd.DataFrame(messages, columns=MESSAGE_COLUMNS)
