"""
Plan step 4: summarise every ticket thread.

Long conversations are condensed into three facts (what the customer wanted,
what happened, how it ended), in English. The summaries feed theme discovery
(step 5), where a model has to read hundreds of tickets at once.

Model: Claude Haiku 5.5 (fast and cheap; summarising is a simple task).
Run from the repo root:  python 01_code_or_coach/step4_summarise.py [--preview | --test]
"""
from pathlib import Path

from src import llm, prepared

MODULE = Path(__file__).resolve().parent
MODEL = "claude-haiku-5-5"
TOOL = {
    "name": "record_summary",
    "description": "Record a three-part summary of one support ticket.",
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_wanted": {"type": "string", "description": "One sentence."},
            "what_happened": {"type": "string", "description": "One or two sentences."},
            "outcome": {"type": "string", "description": "One sentence."},
        },
        "required": ["customer_wanted", "what_happened", "outcome"],
    },
}


def check(item_id, answer):
    if not answer or not all(str(answer.get(k, "")).strip() for k in TOOL["input_schema"]["required"]):
        return None, "missing a summary field"
    return answer, None


def build_step():
    tickets, messages, mode = prepared.load()
    system = (MODULE / "prompts" / "summarise.md").read_text(encoding="utf-8")
    by_ticket = dict(tuple(messages.groupby("ticket_id")))
    requests = {t.ticket_id: llm.tool_request(MODEL, system, prepared.thread_text(t, by_ticket[t.ticket_id]), TOOL, 600)
                for t in tickets.itertuples()}
    prefix = "" if mode == "full" else "sample_"
    return llm.Step("summarise", requests, check, MODULE / "data" / "ai" / f"{prefix}summaries.jsonl",
                    MODULE / "data" / "ai" / "work")


if __name__ == "__main__":
    llm.cli(build_step())
