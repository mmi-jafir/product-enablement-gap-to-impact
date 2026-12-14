"""
The standard ticket format: two tables every later step works with.

Whatever ticketing system the data comes from (Zendesk, a CSV export, forum
posts), a source adapter converts it into these two tables first. That way
redaction, classification and evaluation never need to know where the data
came from. Columns follow docs/data_model.md.
"""
import pandas as pd

TICKET_COLUMNS = [
    "ticket_id", "client_id", "user_id", "created_at", "solved_at", "channel", "language",
    "handled_by", "assigned_agent_id", "tags", "escalated", "jira_resolution", "reopened",
    "csat", "handle_minutes",
]
MESSAGE_COLUMNS = [
    "message_id", "ticket_id", "sequence", "sender_type", "staff_id", "sent_at", "text",
    "content_id_cited",
]
SENDER_TYPES = {"customer", "bot", "agent"}


def handled_by(senders: set) -> str:
    """Who handled a ticket, worked out from who wrote messages in it."""
    if "bot" in senders and "agent" in senders:
        return "bot_then_agent"
    return "bot_only" if "bot" in senders else "agent_only"


def check(tickets: pd.DataFrame, messages: pd.DataFrame) -> None:
    """Stop with a clear message if a source adapter produced something off-format."""
    missing = [c for c in TICKET_COLUMNS if c not in tickets] + [c for c in MESSAGE_COLUMNS if c not in messages]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if not tickets.ticket_id.is_unique:
        raise ValueError("ticket_id is not unique")
    if not set(messages.sender_type) <= SENDER_TYPES:
        raise ValueError(f"unknown sender types: {set(messages.sender_type) - SENDER_TYPES}")
    orphan = set(messages.ticket_id) - set(tickets.ticket_id)
    if orphan:
        raise ValueError(f"{len(orphan)} messages belong to no ticket")
