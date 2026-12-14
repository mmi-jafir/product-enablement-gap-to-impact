"""
Layer-1 check for Module 2 drafts (plain code, no AI).

What it does, in plain words:
  1. Finds every bold term in the draft (menu paths and buttons, written **like this**)
     and checks that the exact same text appears somewhere in the sources.
  2. Finds every number in the draft with the word after it (for example
     "2 working" in "2 working days") and checks that it appears in the sources.
     German drafts are checked against the checked English version instead
     (same numbers), because the sources state numbers in English.
  3. Counts the [NEEDS INPUT: ...] markers a person must answer before approval.
  4. Checks the bot answer length (60-100 words, as the draft prompt asks).

Why: menu names and numbers are the facts a reader acts on. A wrong one sends
the reader to a button that doesn't exist. Code checks them exactly; the AI
checker (prompt 3) handles the rest.

Usage:
  python check_terms.py <draft_en.md> <sources.md> [more source files...]
  python check_terms.py <draft_de.md> <sources.md> [...] --english <draft_en.md>
Exit code 0 = no problems found, 1 = at least one term or number not in the sources.
"""

import re
import sys
from pathlib import Path


def split_outputs(text):
    """Split a draft into its outputs, using the '=== name ===' lines."""
    parts = re.split(r"^=== (\w+) ===\s*$", text, flags=re.MULTILINE)
    # parts = ["", "article", "<text>", "bot_answer", "<text>", ...]
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def strip_front_matter(text):
    """Remove the '---' block at the top of an article (IDs and dates aren't facts)."""
    return re.sub(r"^\s*---.*?---\s*", "", text, count=1, flags=re.DOTALL)


def fact_text(body):
    """The part of a text whose numbers count as facts: no [NEEDS INPUT] markers,
    no list step numbers ("1."), no headings ("Question 1")."""
    text = re.sub(r"\[NEEDS INPUT:.*?\]", "", body)
    text = re.sub(r"^\s*\d+\.\s", "", text, flags=re.MULTILINE)
    text = re.sub(r"^#+ .*$", "", text, flags=re.MULTILINE)
    return text


NUMBER = r"(?<![A-Za-z\d])(\d+(?:[.,]\d+)?)"  # digits stuck to letters (IDs like C003) are skipped


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)

    args = sys.argv[1:]
    english = None
    if "--english" in args:  # German drafts: compare numbers with the checked English
        i = args.index("--english")
        english = split_outputs(Path(args[i + 1]).read_text(encoding="utf-8"))
        del args[i:i + 2]
    draft = Path(args[0]).read_text(encoding="utf-8")
    sources = "\n".join(Path(p).read_text(encoding="utf-8") for p in args[1:])
    outputs = split_outputs(draft) or {"draft": draft}

    problems = 0
    for name, text in outputs.items():
        body = strip_front_matter(text)
        print(f"\n--- {name} ---")

        # 1. Bold terms must appear in the sources exactly as written.
        for term in sorted(set(re.findall(r"\*\*(.+?)\*\*", body))):
            ok = term in sources
            problems += not ok
            print(f"  {'OK     ' if ok else 'MISSING'} bold term: {term}")

        # 2. Numbers (digits stuck to letters, like the ID C003, are skipped).
        #    A number alone proves little ("3" appears somewhere in most
        #    sources), so we check it together with the word after it.
        checkable = fact_text(body)
        found = [(n, w.strip(".,;:!?)\u201c\u201d\"").lower())
                 for n, w in re.findall(NUMBER + r"\s*(\S+)", checkable)]
        if english is None:
            # English draft: "2 working" must appear in the sources.
            for number, word in sorted(set(found)):
                ok = f"{number} {word}" in sources.lower() or f"{number}{word}" in sources.lower()
                problems += not ok
                print(f"  {'OK     ' if ok else 'MISSING'} number: {number} {word}")
        else:
            # German draft: the same numbers as the checked English version.
            en_numbers = sorted(re.findall(NUMBER, fact_text(strip_front_matter(english.get(name, "")))))
            de_numbers = sorted(n for n, _ in found)
            ok = en_numbers == de_numbers
            problems += not ok
            print(f"  {'OK     ' if ok else 'MISMATCH'} numbers vs English: {de_numbers} / {en_numbers}")

        # 3. Open questions for the approver.
        markers = re.findall(r"\[NEEDS INPUT:(.*?)\]", body)
        print(f"  NEEDS INPUT markers: {len(markers)}")
        for m in markers:
            print(f"    -{m}")

        # 4. Bot answer length.
        if name == "bot_answer":
            words = len(body.split())
            ok = 60 <= words <= 100
            problems += not ok
            print(f"  {'OK     ' if ok else 'TOO LONG/SHORT'} length: {words} words (60-100)")

    print(f"\nResult: {'PASS' if problems == 0 else f'{problems} problem(s)'}")
    sys.exit(0 if problems == 0 else 1)


if __name__ == "__main__":
    main()
