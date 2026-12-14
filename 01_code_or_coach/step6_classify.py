"""
Plan step 6: classify every ticket.

Each ticket gets the two labels from docs/decision_rule.md (why did it
happen; was it handled well) plus its theme from the curated codebook, with a
confidence level, a short reason and a quote from the ticket as evidence.
The answer is structured output, so only allowed labels are possible.

What the classifier sees: the redacted conversation, the labelling rules,
the codebook, the product facts and the list of help articles.
What it never sees: the answer key, the planted themes, the visible tags.

Model: Claude Haiku 5.5 (a well-defined task at high volume).
Prompt versions: prompts/classify_v1.md; after studying the mistakes,
prompts/classify_v2.md. Each version's labels are saved separately.

Run from the repo root:
    python 01_code_or_coach/step6_classify.py [--version v1] [--preview | --test]
"""
import argparse
import re
from datetime import date
from pathlib import Path

import pandas as pd

from src import llm, prepared

MODULE = Path(__file__).resolve().parent
REPO = MODULE.parent
MODEL = "claude-haiku-5-5"
CAUSES = ["code", "coach_team", "coach_users", "other", "unclear"]
HANDLING = ["wrong_answer_agent", "wrong_answer_bot", "unnecessary_escalation",
            "bot_couldnt_answer", "too_many_back_and_forths", "handled_well"]


def load_codebook(preview):
    path = MODULE / "codebook" / "codebook.csv"
    if path.exists():
        return pd.read_csv(path, keep_default_na=False)
    if not preview:
        raise SystemExit("No codebook yet. Run step 5 and curate codebook/codebook.csv first.")
    return pd.DataFrame([{"theme_key": "example_theme", "name": "(placeholder: the curated codebook goes here)",
                          "description": "...", "includes": "...", "excludes": "..."}])


def product_facts():
    """The product facts without the file's opening note, which is about this
    project (mentions the classifier and the answer key), not about the product."""
    text = (REPO / "spendstone_world" / "product_facts.md").read_text(encoding="utf-8")
    return "## " + text.split("\n## ", 1)[1]


def system_prompt(version, codebook):
    template = (MODULE / "prompts" / f"classify_{version}.md").read_text(encoding="utf-8")
    content = pd.read_csv(REPO / "spendstone_world" / "master_data" / "content.csv")
    index = "\n".join(f"- {r.content_id}: {r.title_en} ({r.module})" for r in content.itertuples())
    table = "\n".join(f"- `{r.theme_key}`: **{r.name}**. {r.description} Includes: {r.includes} "
                      f"Excludes: {r.excludes}" for r in codebook.itertuples())
    return (template.replace("{decision_rule}", (REPO / "docs" / "decision_rule.md").read_text(encoding="utf-8"))
            .replace("{codebook}", table)
            .replace("{product_facts}", product_facts())
            .replace("{help_center_index}", index))


def tool(codebook):
    keys = list(codebook.theme_key) + ["none_of_these"]
    return {
        "name": "record_labels",
        "description": "Record the labels for one support ticket.",
        "input_schema": {
            "type": "object",
            "properties": {
                "theme_key": {"type": "string", "enum": keys},
                "cause": {"type": "string", "enum": CAUSES},
                "best_guess_if_unclear": {"type": "string", "enum": ["none"] + CAUSES[:4]},
                "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                "handling": {"type": "string", "enum": HANDLING},
                "reason": {"type": "string"},
                "evidence": {"type": "string"},
            },
            "required": ["theme_key", "cause", "best_guess_if_unclear", "confidence", "handling", "reason", "evidence"],
        },
    }


def make_check(texts, version):
    def check(ticket_id, a):
        if not a:
            return None, "no answer"
        if a.get("cause") == "unclear" and a.get("best_guess_if_unclear") == "none":
            return None, "unclear without a best guess"
        if a.get("cause") != "unclear" and a.get("best_guess_if_unclear") != "none":
            a["best_guess_if_unclear"] = "none"   # harmless slip: tidy it, don't fail
        if not a.get("evidence", "").strip():
            return None, "no evidence quote"
        # Is the evidence really quoted from the ticket? (made-up quotes are a quality signal)
        squash = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
        a["evidence_found_in_ticket"] = squash(a["evidence"]) in squash(texts[ticket_id])
        return {**a, "prompt_version": version, "model": MODEL, "labelled_at": date.today().isoformat()}, None
    return check


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="v1")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    tickets, messages, mode = prepared.load()
    codebook = load_codebook(args.preview)
    system = system_prompt(args.version, codebook)
    by_ticket = dict(tuple(messages.groupby("ticket_id")))
    texts = {t.ticket_id: prepared.thread_text(t, by_ticket[t.ticket_id]) for t in tickets.itertuples()}
    requests = {tid: llm.tool_request(MODEL, system, text, tool(codebook), 800) for tid, text in texts.items()}
    prefix = "" if mode == "full" else "sample_"
    step = llm.Step(f"classify_{args.version}", requests, make_check(texts, args.version),
                    MODULE / "data" / "ai" / f"{prefix}ai_labels_{args.version}.jsonl",
                    MODULE / "data" / "ai" / "work")
    if args.preview:
        step.preview()
    elif args.test:
        step.test()
    else:
        step.run()


if __name__ == "__main__":
    main()
