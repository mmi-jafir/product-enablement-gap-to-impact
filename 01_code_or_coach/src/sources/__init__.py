"""
Source adapters: one small module per ticketing system.

Each adapter has a load(path) function that returns (tickets, messages) in
the standard format. Adding a new system (Freshdesk, Intercom, ...) means
adding one module here; nothing downstream changes.
"""
from . import csv_source, zendesk
from ..standard_format import check

ADAPTERS = {"zendesk": zendesk.load, "csv": csv_source.load}


def load(source: str, path):
    tickets, messages = ADAPTERS[source](path)
    check(tickets, messages)
    return tickets, messages
