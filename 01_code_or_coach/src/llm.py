"""
Shared helper for every AI step in Module 1 (summarise, discover themes, classify).

Three design choices, used by every step:

1. Structured output. The model must answer by filling in a "tool" with a
   fixed schema (allowed labels, required fields). The answer is therefore
   always machine-readable, and an invalid label is rejected, not guessed.
2. Batch processing. Many tickets go to the API as one batch: half the price,
   no rate-limit trouble, and safe to interrupt (state is saved, a rerun
   picks up where it stopped; failed tickets are retried).
3. Three modes for every step:
      --preview   no API call, no cost: saves example prompts to look at
      --test      a handful of tickets straight away, for a quick check
      (default)   everything, through the Batch API

The API key is read from the .env file in the repo root, never printed or saved.
"""
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# USD per million tokens (input, output, cache read), checked 9 Dec 2026.
# Haiku's price applies to prompts up to 100K tokens, which every prompt here is.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
}
BATCH_DISCOUNT = 0.5


def client():
    try:
        from dotenv import load_dotenv
        load_dotenv(REPO / ".env")
    except ImportError:
        pass
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("No API key found. Put ANTHROPIC_API_KEY=... in the .env file in the repo "
                 "folder (see data_generation/RUN_STEP4.md, Part A).")
    import anthropic
    return anthropic.Anthropic()


def tool_request(model, system, user, tool, max_tokens=1500):
    """A request that forces the model to answer by filling in `tool`."""
    return {
        "model": model,
        "max_tokens": max_tokens,
        # The system prompt is the same for every ticket, so it is cached
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "tools": [tool],
        "tool_choice": {"type": "tool", "name": tool["name"]},
        "messages": [{"role": "user", "content": user}],
    }


def tool_answer(message):
    """The filled-in tool from a model response, or None."""
    for block in message.content:
        if block.type == "tool_use":
            return block.input
    return None


def cost(model, usages, batch):
    p_in, p_out, p_cache = PRICES.get(model, PRICES["claude-sonnet-5-5"])
    total = 0.0
    for u in usages:
        read = getattr(u, "cache_read_input_tokens", 0) or 0
        write = getattr(u, "cache_creation_input_tokens", 0) or 0
        total += (u.input_tokens * p_in + write * p_in * 1.25 + read * p_cache + u.output_tokens * p_out) / 1e6
    return total * (BATCH_DISCOUNT if batch else 1.0)


class Step:
    """One AI step over many items (usually tickets).

    requests:  {item_id: request params}
    check:     function(item_id, answer dict) -> (record to save, None) or (None, problem)
    out_file:  .jsonl file, one saved record per line (used to resume)
    """

    def __init__(self, name, requests, check, out_file, work_dir):
        self.name, self.requests, self.check = name, requests, check
        self.out_file, self.work_dir = Path(out_file), Path(work_dir)
        self.state_file = self.work_dir / f"{name}_batch_state.json"
        self.failed_file = self.work_dir / f"{name}_failed.csv"

    def done(self):
        if not self.out_file.exists():
            return set()
        return {json.loads(l)["item_id"] for l in self.out_file.read_text(encoding="utf-8").splitlines() if l}

    def _save(self, record):
        self.out_file.parent.mkdir(parents=True, exist_ok=True)
        with self.out_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def preview(self, n=3):
        self.work_dir.mkdir(parents=True, exist_ok=True)
        path = self.work_dir / f"{self.name}_example_prompts.md"
        parts = [f"# {self.name}: example prompts (no API call made)\n"]
        first = next(iter(self.requests.values()))
        parts += ["## System prompt (the same for every item, cached)", "", first["system"][0]["text"], "",
                  "## Answer schema", "", "```json", json.dumps(first["tools"][0]["input_schema"], indent=1), "```", ""]
        for item_id, params in list(self.requests.items())[:n]:
            parts += [f"## Item {item_id}", "", params["messages"][0]["content"], ""]
        path.write_text("\n".join(parts), encoding="utf-8")
        print(f"Saved example prompts to {path} (about {len(first['system'][0]['text']) // 4:,} "
              f"tokens of system prompt, {len(self.requests)} items in total)")

    def test(self, n=5):
        api = client()
        usages, report = [], [f"# {self.name}: test run\n"]
        for item_id, params in list(self.requests.items())[:n]:
            response = api.messages.create(**params)
            usages.append(response.usage)
            record, problem = self.check(item_id, tool_answer(response))
            report += [f"## {item_id}", "", f"Check: {'passed' if problem is None else 'FAILED: ' + problem}", "",
                       "```json", json.dumps(record or tool_answer(response), indent=1, ensure_ascii=False), "```", ""]
        path = self.work_dir / f"{self.name}_test.md"
        path.write_text("\n".join(report), encoding="utf-8")
        model = next(iter(self.requests.values()))["model"]
        print(f"Test done. Cost: about ${cost(model, usages, batch=False):.3f}. Results: {path}")

    def run(self):
        api = client()
        self.work_dir.mkdir(parents=True, exist_ok=True)
        model = next(iter(self.requests.values()))["model"]
        for round_number in range(1, 4):
            state = json.loads(self.state_file.read_text()) if self.state_file.exists() else None
            if state is None:
                todo = {k: v for k, v in self.requests.items() if k not in self.done()}
                if not todo:
                    break
                batch = api.messages.batches.create(
                    requests=[{"custom_id": k, "params": v} for k, v in todo.items()])
                state = {"batch_id": batch.id, "n": len(todo)}
                self.state_file.write_text(json.dumps(state))
                print(f"{self.name}, round {round_number}: sent {len(todo)} items as one batch.")
            while True:
                batch = api.messages.batches.retrieve(state["batch_id"])
                c = batch.request_counts
                print(f"  {time.strftime('%H:%M')} processing {c.processing}, done {c.succeeded}, "
                      f"errors {c.errored}", flush=True)
                if batch.processing_status == "ended":
                    break
                time.sleep(60)
            usages, failed = [], []
            for entry in api.messages.batches.results(state["batch_id"]):
                if entry.result.type != "succeeded":
                    failed.append((entry.custom_id, f"API: {entry.result.type}"))
                    continue
                usages.append(entry.result.message.usage)
                record, problem = self.check(entry.custom_id, tool_answer(entry.result.message))
                if problem:
                    failed.append((entry.custom_id, problem))
                else:
                    self._save({"item_id": entry.custom_id, **record})
            self.state_file.unlink()
            import pandas as pd
            pd.DataFrame(failed, columns=["item_id", "problem"]).to_csv(self.failed_file, index=False)
            print(f"  saved {state['n'] - len(failed)}, retrying {len(failed)}; "
                  f"cost about ${cost(model, usages, batch=True):.3f}")
            if not failed:
                break
        print(f"{self.name}: {len(self.done())} of {len(self.requests)} done.")


def cli(step):
    """Standard command line for every step: --preview, --test, or a full run."""
    import argparse
    parser = argparse.ArgumentParser(description=step.name)
    parser.add_argument("--preview", action="store_true", help="save example prompts, no API call")
    parser.add_argument("--test", action="store_true", help="run a few items now")
    args = parser.parse_args()
    if args.preview:
        step.preview()
    elif args.test:
        step.test()
    else:
        step.run()
