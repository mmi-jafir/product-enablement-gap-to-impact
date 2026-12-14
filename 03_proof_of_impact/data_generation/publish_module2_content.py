"""
Publishes Module 2's approved content in the Spendstone world, on the dates
set in spec_after.md: the two articles go into the help center (English and
German), and all four items get a row in the content master table.

Safe to run more than once: existing rows and files are replaced, not doubled.

How to run (from the repo root):
    python 03_proof_of_impact/data_generation/publish_module2_content.py
"""
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
APPROVED = REPO / "02_gap_to_guide" / "approved"
WORLD = REPO / "spendstone_world"

ITEMS = [  # content_id, type, theme, published, note
    ("C026", "article", "TH04", "2026-03-02", "Module 2 (EB-3): substitutes and reassignment. Closes the missing-article gap."),
    ("C027", "article", "TH03", "2026-02-16", "Module 2 (EB-1): what to do when the Release button is missing."),
    ("C028", "quiz", "TH03", "2026-02-16", "Module 2 (EB-1): quiz for support agents. Internal, not in the help center."),
    ("C029", "training", "TH03", "2026-02-16", "Module 2 (EB-1): training for new support agents. Internal, not in the help center."),
]


def front_matter(text):
    m = re.match(r"\s*---\n(.*?)\n---\n", text, re.S)
    return dict(l.split(": ", 1) for l in m.group(1).splitlines() if ": " in l), text[m.end():]


rows = []
for cid, kind, theme, published, note in ITEMS:
    meta, paths = {}, {}
    for lang in ["en", "de"]:
        fm, body = front_matter((APPROVED / lang / f"{cid}.md").read_text(encoding="utf-8"))
        meta[lang] = fm
        if kind == "article":
            # Same front matter as the existing help-center articles
            out = WORLD / "help_center" / lang / f"{cid}.md"
            out.write_text(f"---\ncontent_id: {cid}\nlanguage: {lang}\ntitle: {fm['title']}\nmodule: {fm['module']}\n"
                           f"published: {published}\n---\n{body}", encoding="utf-8")
            paths[lang] = f"spendstone_world/help_center/{lang}/{cid}.md"
        else:
            paths[lang] = f"02_gap_to_guide/approved/{lang}/{cid}.md"
    rows.append({"content_id": cid, "content_type": kind, "title_en": meta["en"]["title"].strip('"'),
                 "title_de": meta["de"]["title"].strip('"'), "module": meta["en"]["module"], "theme_id": theme,
                 "published_date": published, "status": "live", "scope_note": note,
                 "path_en": paths["en"], "path_de": paths["de"]})

content_file = WORLD / "master_data" / "content.csv"
content = pd.read_csv(content_file)
content = pd.concat([content[~content.content_id.isin([r["content_id"] for r in rows])], pd.DataFrame(rows)])
content.to_csv(content_file, index=False)
print(f"Published C026-C029: {len(content)} content items in the master table; C026 and C027 added to the help center.")
