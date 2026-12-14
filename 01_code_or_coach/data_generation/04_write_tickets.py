"""
Step 4 of the Spendstone data generator: write the conversations.

For each of the 1,000 ticket skeletons from step 3, an LLM (Claude Sonnet)
writes the actual messages: what the customer, the bot and the support agent
say. Code builds a "ticket card" for each skeleton that describes the
situation in plain language (never the label names, so the classifier later
can't just match words), and checks every answer before saving it.

Three ways to run it (from the repo root):

    python 01_code_or_coach/data_generation/04_write_tickets.py --preview
        No API, no cost. Saves 5 example ticket cards to work/example_prompts.md.

    python 01_code_or_coach/data_generation/04_write_tickets.py --test
        Writes 10 varied tickets straight away (a few cents) and saves them in a
        readable file, work/test_conversations.md, for review.

    python 01_code_or_coach/data_generation/04_write_tickets.py
        Writes all remaining tickets through the Batch API (half price). Waits
        until the batch is done; safe to close and run again later, it picks
        up where it stopped. Tickets that fail a check are retried.

Results: work/conversations.jsonl (one line per ticket). Needs an Anthropic
API key in a .env file (see .env.example). The key is never printed or saved.
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import config as cfg

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
PROMPTS = HERE / "prompts"
OUTPUT = WORK / "conversations.jsonl"
STATE = WORK / "batch_state.json"
FAILED = WORK / "failed_tickets.csv"

PII_PLACEHOLDER = {"name": "[[NAME]]", "email": "[[EMAIL]]",
                   "phone": "[[PHONE]]", "iban": "[[IBAN]]"}
PII_HINT = {
    "name": "for example in a sign-off with their name",
    "email": "for example \"you can reach me at [[EMAIL]]\"",
    "phone": "for example \"call me on [[PHONE]]\"",
    "iban": "for example when mentioning a bank account number",
}
# Words that must never appear in a conversation: they would reveal the plan
LEAK_WORDS = ["coach_", "coach users", "coach team", "handled_well", "bot_couldnt",
              "wrong_answer", "planted", "skeleton", "answer key", "test data",
              "synthetic", "[[", "th0", "th1"]
STOPWORDS = {"en": {"the", "and", "is", "to", "you", "i"},
             "de": {"der", "die", "und", "ist", "sie", "ich"}}


# ===========================================================================
# Loading everything the ticket cards need
# ===========================================================================
def load_inputs():
    skeletons = pd.read_csv(WORK / "ticket_skeletons.csv", keep_default_na=False)
    clients = pd.read_csv(cfg.MASTER_DATA_DIR / "clients.csv").set_index("client_id")
    content = pd.read_csv(cfg.MASTER_DATA_DIR / "content.csv").set_index("content_id")
    scenarios = pd.read_csv(PROMPTS / "scenarios.csv").set_index(["theme_id", "cause"]).situations
    text = pd.read_csv(PROMPTS / "instructions.csv")
    instructions = {(k, key): v for k, key, v in text.itertuples(index=False)}
    personas = pd.read_csv(PROMPTS / "personas.csv").set_index("role").persona
    system = (PROMPTS / "system_prompt.md").read_text(encoding="utf-8").replace(
        "{product_facts}", (cfg.WORLD_DIR / "product_facts.md").read_text(encoding="utf-8"))
    return skeletons, clients, content, scenarios, instructions, personas, system


def article_body(content_id, language):
    """The help article text without its header block."""
    path = cfg.HELP_CENTER_DIR / language / f"{content_id}.md"
    return path.read_text(encoding="utf-8").split("---", 2)[2].strip()


# ===========================================================================
# The order of messages, decided by code so every answer can be checked
# ===========================================================================
def sender_sequence(t):
    n = int(t.n_messages)
    if t.handled_by == "bot_only":
        return ["customer", "bot"] * (n // 2) + (["customer"] if n % 2 else [])
    if t.handled_by == "agent_only":
        return ["customer", "agent"] * (n // 2) + (["customer"] if n % 2 else [])
    # Bot first (2 or 4 messages, ending with the handover), then the agent
    bot_part = 4 if n >= 7 else 2
    rest = n - bot_part
    return ["customer", "bot"] * (bot_part // 2) + (["agent", "customer"] * rest)[:rest]


# ===========================================================================
# The ticket card: everything the writer needs, in plain language
# ===========================================================================
def ticket_card(t, clients, content, scenarios, instructions, personas):
    rng = np.random.default_rng(int(t.ticket_id[1:]))  # same choice every run
    client = clients.loc[t.client_id]
    lang = "German" if t.language == "de" else "English"
    cause = t.best_guess_if_unclear if t.cause == "unclear" else t.cause
    # Situations tagged "[role]" only fit that role; untagged ones fit anyone
    situations = []
    for s in scenarios[(t.theme_id, cause)].split(" || "):
        m = re.match(r"\[(\w+)\] (.*)", s)
        if m is None or m.group(1) == t.user_role:
            situations.append(m.group(2) if m else s)
    situation = situations[rng.integers(len(situations))]
    month = pd.Timestamp(t.created_at).strftime("%B %Y")

    lines = [f"# Ticket card {t.ticket_id}", "",
             f"**Language:** {lang}"]
    if t.language == "de" and client.country == "CH":
        lines.append("Swiss customer: write 'ss' instead of 'ß' in the customer's messages; amounts may be in CHF.")
    elif t.language == "de" and client.country == "AT":
        lines.append("Austrian customer: Austrian German is fine (for example 'Jänner').")
    lines += [f"**When:** {month}",
              f"**Who writes:** {personas[t.user_role]} Their company ({client.industry.lower()}) "
              f"is based in {dict(DE='Germany', AT='Austria', CH='Switzerland')[client.country]}.",
              "", "## What really happened", situation]
    if t.cause == "unclear":
        lines += ["", instructions[("extra", "unclear")]]
    if t.is_tricky in (True, "True"):
        lines += ["", "## Make it tricky", instructions[("tricky", t.tricky_type)]]

    lines += ["", "## How the conversation goes", instructions[("structure", t.handled_by)],
              instructions[("handling", t.handling)]]
    if t.handling == "wrong_answer_bot" and t.handled_by == "bot_only":
        lines.append(instructions[("handling", "wrong_answer_bot_end")])
    if t.handled_by == "bot_only" and t.cause in ("code", "coach_team") and t.handling == "handled_well":
        lines.append(instructions[("extra", f"bot_only_{t.cause}")])
    if t.jira_resolution == "bug_confirmed":
        lines.append(instructions[("extra", "escalated_bug")])
    if t.reopened == "yes":
        lines.append(instructions[("extra", "reopened")])

    if t.handled_by != "agent_only":
        lines += ["", "## What the bot knows"]
        if t.content_id_cited:
            title = content.loc[t.content_id_cited, "title_de" if t.language == "de" else "title_en"]
            lines += [f"The bot uses this help article (and nothing else): \"{title}\"", "",
                      article_body(t.content_id_cited, t.language)]
        else:
            lines.append("The bot finds no help article on this topic.")

    if t.has_fake_pii in (True, "True"):
        ph = PII_PLACEHOLDER[t.pii_type]
        lines += ["", "## Placeholder",
                  f"Include the placeholder {ph} exactly once, in one of the customer's messages, "
                  f"where a real customer would naturally write it ({PII_HINT[t.pii_type]}). "
                  "Write it exactly like that, with the square brackets."]

    seq = sender_sequence(t)
    lines += ["", "## Messages to write",
              f"Exactly {len(seq)} messages, in this order: "
              + ", ".join(f"{i}. {s}" for i, s in enumerate(seq, 1)) + "."]
    return "\n".join(lines), seq


def request_params(system, card):
    return {
        "model": cfg.GENERATOR_MODEL,
        "max_tokens": cfg.MAX_OUTPUT_TOKENS,
        # The long system prompt is the same for every ticket, so it is cached
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": card}],
    }


# ===========================================================================
# Checking each answer before it is saved
# ===========================================================================
def check_answer(raw_text, t, seq):
    """Return (messages, None) if the answer passes, else (None, reason)."""
    text = re.sub(r"^```(?:json)?|```$", "", raw_text.strip(), flags=re.M).strip()
    try:
        messages = json.loads(text)["messages"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return None, "not valid JSON in the agreed format"
    senders = [m.get("sender") for m in messages]
    if senders != seq:
        return None, f"message order {senders} instead of {seq}"
    if any(not str(m.get("text", "")).strip() for m in messages):
        return None, "empty message"

    joined = " ".join(m["text"] for m in messages)
    lower = joined.lower()
    words = re.findall(r"[a-zäöüß]+", lower)
    own = sum(w in STOPWORDS[t.language] for w in words)
    other = sum(w in STOPWORDS["de" if t.language == "en" else "en"] for w in words)
    if own <= other:
        return None, f"not written in {t.language}"

    if t.has_fake_pii in (True, "True"):
        ph = PII_PLACEHOLDER[t.pii_type]
        if joined.count(ph) != 1:
            return None, f"placeholder {ph} appears {joined.count(ph)} times"
        if not any(ph in m["text"] for m in messages if m["sender"] == "customer"):
            return None, "placeholder not in a customer message"
        lower = lower.replace(ph.lower(), "")
    for word in LEAK_WORDS:
        if word in lower:
            return None, f"contains the forbidden word '{word}'"
    if re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", lower):
        return None, "contains a real-looking email address"
    return messages, None


# ===========================================================================
# Saving and cost
# ===========================================================================
def done_ids():
    if not OUTPUT.exists():
        return set()
    return {json.loads(line)["ticket_id"] for line in OUTPUT.read_text(encoding="utf-8").splitlines() if line}


def save(ticket_id, messages, model):
    with OUTPUT.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ticket_id": ticket_id, "model": model, "messages": messages},
                           ensure_ascii=False) + "\n")


def cost(usage_list, batch):
    """Approximate cost in USD from the token counts the API reports."""
    factor = cfg.BATCH_DISCOUNT if batch else 1.0
    total = 0.0
    for u in usage_list:
        cache_read = getattr(u, "cache_read_input_tokens", 0) or 0
        cache_write = getattr(u, "cache_creation_input_tokens", 0) or 0
        total += (u.input_tokens + 1.25 * cache_write + 0.05 * cache_read) * cfg.PRICE_INPUT_PER_M / 1e6
        total += u.output_tokens * cfg.PRICE_OUTPUT_PER_M / 1e6
    return total * factor


def get_client():
    try:
        from dotenv import load_dotenv
        load_dotenv(cfg.REPO_ROOT / ".env")
    except ImportError:
        pass
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("No API key found. Copy .env.example to .env in the repo folder and paste "
                 "your key after ANTHROPIC_API_KEY= (see the step 4 guide).")
    import anthropic
    return anthropic.Anthropic()


# ===========================================================================
# The three modes
# ===========================================================================
def pick_test_tickets(skeletons):
    """10 tickets that together cover the hard cases."""
    s = skeletons
    wanted = [
        (s.language == "de") & (s.theme_id == "TH07"),
        s.handling == "bot_couldnt_answer",
        (s.handling == "wrong_answer_agent") & (s.theme_id == "TH03"),
        s.handling == "unnecessary_escalation",
        s.cause == "unclear",
        s.tricky_type == "misleading_wording",
        s.has_fake_pii & (s.pii_type == "iban"),
        s.handling == "too_many_back_and_forths",
        (s.handled_by == "agent_only") & (s.jira_resolution == "bug_confirmed"),
        (s.theme_id == "TH05") & (s.cause == "coach_users"),
    ]
    chosen = []
    for mask in wanted:
        for i in s.index[mask]:
            if i not in chosen:
                chosen.append(i)
                break
    return s.loc[chosen[: cfg.N_TEST_TICKETS]]


def run_preview(inputs):
    skeletons, clients, content, scenarios, instructions, personas, system = inputs
    sample = pick_test_tickets(skeletons).head(5)
    parts = ["# Example ticket cards (no API call made)\n",
             f"System prompt: about {len(system) // 4:,} tokens, sent once per ticket and cached.\n"]
    for t in sample.itertuples():
        card, _ = ticket_card(t, clients, content, scenarios, instructions, personas)
        parts += ["---", card, ""]
    WORK.mkdir(exist_ok=True)
    (WORK / "example_prompts.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"Saved {len(sample)} example ticket cards to {WORK / 'example_prompts.md'}")


def run_test(inputs):
    skeletons, clients, content, scenarios, instructions, personas, system = inputs
    client = get_client()
    sample = pick_test_tickets(skeletons)
    report, rows, usage = ["# Test conversations (review before the full run)\n"], [], []
    for t in sample.itertuples():
        card, seq = ticket_card(t, clients, content, scenarios, instructions, personas)
        print(f"Writing {t.ticket_id} ...", flush=True)
        response = client.messages.create(**request_params(system, card))
        usage.append(response.usage)
        raw = "".join(b.text for b in response.content if b.type == "text")
        messages, problem = check_answer(raw, t, seq)
        rows.append({"ticket_id": t.ticket_id, "messages": messages, "problem": problem})
        report += ["---", f"## {t.ticket_id}",
                   f"Planned: {t.theme_id} · {t.cause} · {t.handling} · {t.handled_by} · "
                   f"{t.language} · tricky: {t.tricky_type or 'no'} · placeholder: {t.pii_type or 'no'}",
                   f"Check: {'passed' if problem is None else 'FAILED: ' + problem}", ""]
        for m in (messages or []):
            report += [f"**{m['sender']}:** {m['text']}", ""]
        if messages is None:
            report += ["Raw answer:", "```", raw, "```", ""]
    WORK.mkdir(exist_ok=True)
    (WORK / "test_conversations.md").write_text("\n".join(report), encoding="utf-8")
    passed = sum(r["problem"] is None for r in rows)
    print(f"\n{passed} of {len(rows)} passed the checks. Cost: about ${cost(usage, batch=False):.2f}")
    print(f"Saved for review: {WORK / 'test_conversations.md'}")


def run_batch(inputs):
    skeletons, clients, content, scenarios, instructions, personas, system = inputs
    client = get_client()
    WORK.mkdir(exist_ok=True)
    by_id = skeletons.set_index("ticket_id", drop=False)

    for round_number in range(1, 4):  # up to 3 rounds, so failed tickets are retried
        state = json.loads(STATE.read_text()) if STATE.exists() else None
        if state is None:
            todo = [t for t in skeletons.itertuples() if t.ticket_id not in done_ids()]
            if not todo:
                print("All tickets are written.")
                return
            requests = []
            for t in todo:
                card, _ = ticket_card(t, clients, content, scenarios, instructions, personas)
                requests.append({"custom_id": t.ticket_id, "params": request_params(system, card)})
            batch = client.messages.batches.create(requests=requests)
            state = {"batch_id": batch.id, "n_requests": len(requests),
                     "submitted": time.strftime("%Y-%m-%d %H:%M")}
            STATE.write_text(json.dumps(state))
            print(f"Round {round_number}: sent {len(requests)} tickets as one batch.")

        # Wait for the batch to finish (you can close the window and run again later)
        while True:
            batch = client.messages.batches.retrieve(state["batch_id"])
            c = batch.request_counts
            print(f"  {time.strftime('%H:%M')} processing: {c.processing}, done: {c.succeeded}, "
                  f"errors: {c.errored}", flush=True)
            if batch.processing_status == "ended":
                break
            time.sleep(cfg.BATCH_POLL_SECONDS)

        # Collect, check and save
        usage, failed = [], []
        for entry in client.messages.batches.results(state["batch_id"]):
            t = by_id.loc[entry.custom_id]
            if entry.result.type != "succeeded":
                failed.append((entry.custom_id, f"API: {entry.result.type}"))
                continue
            message = entry.result.message
            usage.append(message.usage)
            raw = "".join(b.text for b in message.content if b.type == "text")
            messages, problem = check_answer(raw, t, sender_sequence(t))
            if problem:
                failed.append((entry.custom_id, problem))
            else:
                save(entry.custom_id, messages, cfg.GENERATOR_MODEL)
        STATE.unlink()
        pd.DataFrame(failed, columns=["ticket_id", "problem"]).to_csv(FAILED, index=False)
        saved = state["n_requests"] - len(failed)
        print(f"Round {round_number}: {saved} saved, {len(failed)} to retry. "
              f"Cost of this round: about ${cost(usage, batch=True):.2f}")
        if not failed:
            break

    print(f"\nWritten so far: {len(done_ids())} of {len(skeletons)} tickets.")
    if len(done_ids()) < len(skeletons):
        print(f"Some tickets still failed (see {FAILED}). Run the same command again to retry them.")
    else:
        print("All tickets are written. Next: upload work/conversations.jsonl in the chat.")


def main():
    parser = argparse.ArgumentParser(description="Write the Spendstone ticket conversations.")
    parser.add_argument("--preview", action="store_true", help="save example ticket cards, no API call")
    parser.add_argument("--test", action="store_true", help="write 10 test tickets now")
    args = parser.parse_args()
    inputs = load_inputs()
    if args.preview:
        run_preview(inputs)
    elif args.test:
        run_test(inputs)
    else:
        run_batch(inputs)


if __name__ == "__main__":
    main()
