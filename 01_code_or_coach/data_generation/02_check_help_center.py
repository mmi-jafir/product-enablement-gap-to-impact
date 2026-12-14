"""
Step 2 of the Spendstone data generator: check the help center.

The 25 help articles (English and German, 50 files) were written with Claude
and saved in spendstone_world/help_center/. Because they were written by an
AI, this script checks them with plain code before anything depends on them.

What it checks:
  1. Every article in content.csv exists in both languages, and nothing extra.
  2. Each file's header (id, language, title, publish date) matches content.csv.
  3. The PLANTED GAPS are real: no article explains substitutes (theme 4),
     where suppliers see payment status (theme 15), or licences and billing
     (theme 12). If an article leaked this, the bot could answer those
     questions and planted finding 2 would disappear.
  4. English and German versions have the same structure (same number of
     headings, steps and table rows), a sign the translation is complete.
  5. Each file is really in its language, and of help-article length.
  6. No personal data (emails, phone numbers, IBANs) appears in any article.

How to run (from the repo root):
    python 01_code_or_coach/data_generation/02_check_help_center.py
"""
import re

import pandas as pd

import config as cfg

# Words that would reveal a planted gap. Lower case; matched as text fragments.
FORBIDDEN = {
    "theme 4 (substitutes)": ["substitute", "out of office", "out-of-office",
                              "deputy", "delegat", "reassign", "absence",
                              "vertret", "abwesen", "delegier", "neu zuweisen"],
    "theme 15 (supplier payment status)": ["payment status", "payment scheduled",
                                           "payment column", "zahlungsstatus",
                                           "zahlung geplant", "spalte zahlung"],
    "theme 12 (licences and billing)": ["licence", "license", "seat", "billing",
                                        "lizenz", "abrechnung von spendstone"],
}

PERSONAL_DATA = {
    "email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "IBAN": r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,}",
    "phone number": r"\+?\d[\d /-]{8,}\d",
}

# Very common words, used to confirm each file is in the right language
STOPWORDS = {"en": {"the", "and", "is", "to", "your", "you"},
             "de": {"der", "die", "und", "ist", "sie", "ihre"}}


def read_article(path):
    """Split a file into its header (front matter) and its text."""
    text = path.read_text(encoding="utf-8")
    _, header, body = text.split("---", 2)
    meta = {}
    for line in header.strip().splitlines():
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"')
    return meta, body


def structure(body):
    """Count headings, list items and table rows: the 'skeleton' of an article."""
    lines = body.splitlines()
    return (sum(l.startswith("#") for l in lines),
            sum(bool(re.match(r"\s*(\d+\.|-) ", l)) for l in lines),
            sum(l.startswith("|") for l in lines))


def main():
    content = pd.read_csv(cfg.MASTER_DATA_DIR / "content.csv")
    problems = []

    # 1. Completeness
    for lang in ["en", "de"]:
        on_disk = {p.stem for p in (cfg.HELP_CENTER_DIR / lang).glob("*.md")}
        expected = set(content.content_id)
        if on_disk != expected:
            problems.append(f"{lang}: missing {expected - on_disk}, extra {on_disk - expected}")

    skeletons = {}
    for row in content.itertuples():
        for lang in ["en", "de"]:
            path = cfg.HELP_CENTER_DIR / lang / f"{row.content_id}.md"
            if not path.exists():
                continue
            meta, body = read_article(path)
            where = f"{row.content_id} ({lang})"

            # 2. Header matches the master data
            title = row.title_en if lang == "en" else row.title_de
            expected = {"content_id": row.content_id, "language": lang,
                        "title": title, "published": row.published_date}
            for key, value in expected.items():
                if meta.get(key) != value:
                    problems.append(f"{where}: header {key} is '{meta.get(key)}', expected '{value}'")

            # 3. Planted gaps stay gaps
            lower = body.lower()
            for gap, words in FORBIDDEN.items():
                for word in words:
                    if word in lower:
                        problems.append(f"{where}: mentions '{word}', which would close the {gap} gap")

            # 5. Right language, sensible length
            words = re.findall(r"[a-zäöüß]+", lower)
            own = sum(w in STOPWORDS[lang] for w in words)
            other = sum(w in STOPWORDS["de" if lang == "en" else "en"] for w in words)
            if own <= other:
                problems.append(f"{where}: doesn't look like {lang}")
            if not 120 <= len(words) <= 450:
                problems.append(f"{where}: {len(words)} words (expected 120-450)")

            # 6. No personal data
            for kind, pattern in PERSONAL_DATA.items():
                if re.search(pattern, body):
                    problems.append(f"{where}: looks like it contains an {kind}")

            skeletons[(row.content_id, lang)] = structure(body)

    # 4. English and German have the same skeleton
    for cid in content.content_id:
        en, de = skeletons.get((cid, "en")), skeletons.get((cid, "de"))
        if en and de and en != de:
            problems.append(f"{cid}: structure differs, en {en} vs de {de} "
                            "(headings, list items, table rows)")

    if problems:
        print(f"{len(problems)} problem(s) found:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)

    word_counts = [len(read_article(cfg.HELP_CENTER_DIR / "en" / f"{c}.md")[1].split())
                   for c in content.content_id]
    print("All checks passed.")
    print(f"Articles: {len(content)} x 2 languages | English length: "
          f"{min(word_counts)}-{max(word_counts)} words (median {sorted(word_counts)[12]})")
    print("Planted gaps confirmed: no article covers themes 4, 12 or 15.")


if __name__ == "__main__":
    main()
