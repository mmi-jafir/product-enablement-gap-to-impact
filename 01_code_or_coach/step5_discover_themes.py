"""
Plan step 5: discover themes, then a human curates the codebook.

A model reads the summaries of 200 random tickets and proposes a codebook of
themes, named after what customers experience. Because the dataset has 15
planted themes, this step doubles as a test: does the model find them on its
own? The report checks that against the answer key; the model never sees it.

The proposal is a DRAFT. A person reviews it (merge, split, rename, sharpen
descriptions) and saves the result as codebook/codebook.csv, which the
classifier then uses. See codebook/README.md.

Model: Claude Sonnet 5.5 (one call; needs judgement across many tickets).
Run from the repo root:  python 01_code_or_coach/step5_discover_themes.py [--preview]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src import llm

MODULE = Path(__file__).resolve().parent
CODEBOOK = MODULE / "codebook"
MODEL = "claude-sonnet-5-5"
SAMPLE_SIZE = 200
TOOL = {
    "name": "propose_codebook",
    "description": "Propose a codebook of support ticket themes.",
    "input_schema": {
        "type": "object",
        "properties": {"themes": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "theme_key": {"type": "string", "description": "snake_case, e.g. invoice_blocked_in_matching"},
                "name": {"type": "string", "description": "What the customer experiences"},
                "description": {"type": "string"},
                "includes": {"type": "string", "description": "Typical tickets that belong here"},
                "excludes": {"type": "string", "description": "Similar tickets that do NOT belong here, and where they go"},
                "example_ticket_ids": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["theme_key", "name", "description", "includes", "excludes", "example_ticket_ids"],
        }}},
        "required": ["themes"],
    },
}


def load_summaries():
    for prefix in ["", "sample_"]:
        path = MODULE / "data" / "ai" / f"{prefix}summaries.jsonl"
        if path.exists():
            rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l]
            return pd.DataFrame(rows), prefix
    return None, None


def build_request(summaries):
    rng = np.random.default_rng(42)
    sample = summaries.iloc[rng.permutation(len(summaries))[:SAMPLE_SIZE]]
    lines = [f"{r.item_id}: wanted: {r.customer_wanted} | happened: {r.what_happened} | outcome: {r.outcome}"
             for r in sample.itertuples()]
    system = (MODULE / "prompts" / "discover_themes.md").read_text(encoding="utf-8")
    user = f"Summaries of {len(lines)} random tickets:\n\n" + "\n".join(lines)
    return llm.tool_request(MODEL, system, user, TOOL, max_tokens=8000)


def evaluate(themes, answer_key):
    """How well did discovery recover the planted themes? (Answer key used here only.)"""
    truth = answer_key.set_index("ticket_id").theme_id
    rows = []
    for t in themes:
        true = pd.Series([truth.get(i) for i in t["example_ticket_ids"]]).dropna()
        top = true.value_counts()
        rows.append({"theme_key": t["theme_key"], "name": t["name"],
                     "examples": len(t["example_ticket_ids"]),
                     "best_matching_planted_theme": top.index[0] if len(top) else "",
                     "purity": f"{top.iloc[0] / len(true):.0%}" if len(top) else ""})
    report = pd.DataFrame(rows)
    found = set(report.best_matching_planted_theme) - {""}
    all_planted = set(answer_key.theme_id)
    return report, found, all_planted - found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    summaries, prefix = load_summaries()
    if summaries is None:
        if not args.preview:
            raise SystemExit("No summaries yet. Run step4_summarise.py first.")
        summaries = pd.DataFrame([{"item_id": "T00001", "customer_wanted": "(summaries appear here after step 4)",
                                   "what_happened": "...", "outcome": "..."}])
        prefix = "sample_"
    request = build_request(summaries)
    work = MODULE / "data" / "ai" / "work"
    work.mkdir(parents=True, exist_ok=True)
    if args.preview:
        path = work / "discover_themes_example_prompt.md"
        path.write_text("# Theme discovery prompt (no API call made)\n\n## System\n\n" + request["system"][0]["text"]
                        + "\n\n## User (first 2,000 characters)\n\n" + request["messages"][0]["content"][:2000],
                        encoding="utf-8")
        print(f"Saved {path}")
        return

    response = llm.client().messages.create(**request)
    themes = llm.tool_answer(response)["themes"]
    CODEBOOK.mkdir(exist_ok=True)
    proposed = pd.DataFrame(themes)
    proposed["example_ticket_ids"] = proposed.example_ticket_ids.map(", ".join)
    proposed.to_csv(CODEBOOK / f"{prefix}proposed_codebook.csv", index=False)
    if not (CODEBOOK / "codebook.csv").exists() and prefix == "":
        proposed.drop(columns="example_ticket_ids").to_csv(CODEBOOK / "codebook.csv", index=False)

    key_path = MODULE / "data" / "answer_key" / f"{prefix}answer_key.csv"
    if prefix == "sample_":
        key_path = MODULE / "data_generation" / "sample" / "sample_answer_key.csv"
    report, found, missed = evaluate(themes, pd.read_csv(key_path))
    lines = ["# Theme discovery report", "",
             f"{len(themes)} themes proposed from {min(SAMPLE_SIZE, len(summaries))} ticket summaries "
             f"(model: {MODEL}, cost about ${llm.cost(MODEL, [response.usage], batch=False):.2f}).", "",
             f"**Planted themes recovered: {len(found)} of {len(found) + len(missed)}.** "
             f"Missed: {', '.join(sorted(missed)) or 'none'}.", "",
             "Each proposed theme is matched to the planted theme most of its example tickets belong to. "
             "Purity = share of its examples from that planted theme. The model never saw the planted themes.", "",
             report.to_markdown(index=False), "",
             "Next: curate `codebook.csv` (see README.md in this folder)."]
    (CODEBOOK / f"{prefix}discovery_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:5]))


if __name__ == "__main__":
    main()
