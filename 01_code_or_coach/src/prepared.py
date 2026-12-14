"""
Loading the prepared tickets (output of notebooks/01_prepare_data.ipynb) and
formatting one ticket as plain text for the AI steps.

Only REDACTED text is used here: the processed messages table never contains
the original personal details.
"""
from pathlib import Path

import pandas as pd

MODULE = Path(__file__).resolve().parents[1]
PROCESSED = MODULE / "data" / "processed"


def load():
    """Return (tickets, messages, mode). Uses the full data if it exists,
    otherwise the 10-ticket worked sample."""
    mode, prefix = ("full", "") if (PROCESSED / "tickets.csv").exists() else ("sample", "sample_")
    tickets = pd.read_csv(PROCESSED / f"{prefix}tickets.csv", keep_default_na=False)
    messages = pd.read_csv(PROCESSED / f"{prefix}messages.csv", keep_default_na=False)
    return tickets, messages.sort_values(["ticket_id", "sequence"]), mode


SENDER = {"customer": "Customer", "bot": "Bot", "agent": "Support agent"}
CHANNEL = {"in_app_chat": "in-app chat", "email": "email"}


def thread_text(ticket, msgs):
    """One ticket as text: a short header, then the numbered messages.

    Deliberately NOT included: the visible tags (they are unreliable, and
    tag reliability is measured separately) and anything from the answer key.
    """
    escalated = "no"
    if ticket.escalated == "yes":
        escalated = f"yes (engineering's verdict: {ticket.jira_resolution.replace('_', ' ')})"
    lines = [f"Ticket {ticket.ticket_id} | channel: {CHANNEL.get(ticket.channel, ticket.channel)} | "
             f"language: {ticket.language} | escalated to engineering: {escalated} | "
             f"reopened: {ticket.reopened}", ""]
    for m in msgs.itertuples():
        who = SENDER[m.sender_type]
        if m.sender_type == "bot" and m.content_id_cited:
            who += f" (answered from help article {m.content_id_cited})"
        lines.append(f"[{m.sequence}] {who}: {m.text}")
    return "\n".join(lines)
