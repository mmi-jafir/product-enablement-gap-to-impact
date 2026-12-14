"""
Plan step 7 (part): hand labels for 150 random tickets.

The AI's accuracy is checked in two ways: against the answer key (all 1,000
tickets) and against a person (150 random tickets). The person must label
BEFORE seeing the AI's answers, or their labels would be nudged by them.
This script makes that easy:

    python 01_code_or_coach/hand_labels.py            create evaluation/hand_labelling_sheet.xlsx
    python 01_code_or_coach/hand_labels.py --import   read the filled-in sheet into data/labels/manual_labels.csv

The sheet contains only the redacted conversations: no AI labels, no answer key.
"""
import argparse
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from src import prepared

MODULE = Path(__file__).resolve().parent
N_TICKETS = 150
CAUSES = ["code", "coach_team", "coach_users", "other", "unclear"]
HANDLING = ["wrong_answer_agent", "wrong_answer_bot", "unnecessary_escalation",
            "bot_couldnt_answer", "too_many_back_and_forths", "handled_well"]
INPUT_COLUMNS = ["theme_key", "cause", "best_guess_if_unclear", "handling", "note"]
FONT, BOLD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
YELLOW = PatternFill("solid", start_color="FFFF00")
GREY = PatternFill("solid", start_color="D9D9D9")


def paths(mode):
    prefix = "" if mode == "full" else "sample_"
    return (MODULE / "evaluation" / f"{prefix}hand_labelling_sheet.xlsx",
            MODULE / "data" / "labels" / f"{prefix}manual_labels.csv")


def create():
    tickets, messages, mode = prepared.load()
    sheet_path, _ = paths(mode)
    rng = np.random.default_rng(7)
    chosen = tickets.iloc[np.sort(rng.permutation(len(tickets))[:N_TICKETS])]
    by_ticket = dict(tuple(messages.groupby("ticket_id")))
    codebook_path = MODULE / "codebook" / "codebook.csv"
    theme_keys = (list(pd.read_csv(codebook_path).theme_key) + ["none_of_these"]
                  if codebook_path.exists() else None)

    wb = Workbook()
    info = wb.active
    info.title = "Instructions"
    rows = [
        ("Hand-labelling sheet: Spendstone support tickets", BOLD),
        ("", None),
        (f"Label each of the {len(chosen)} tickets on the 'Labels' sheet. Fill in the YELLOW cells only.", None),
        ("Follow docs/decision_rule.md exactly: the same rules the AI uses.", None),
        ("Label every ticket BEFORE looking at any AI labels.", BOLD),
        ("", None),
        ("Column", BOLD), ("theme_key: the theme from codebook/codebook.csv (dropdown)", None),
        ("cause: why the ticket happened (dropdown)", None),
        ("best_guess_if_unclear: only if cause is 'unclear', otherwise leave empty", None),
        ("handling: the most serious handling label that applies (dropdown)", None),
        ("note: optional, e.g. why a ticket was hard to decide", None),
        ("", None),
        ("Example of a filled-in row (format only):", BOLD),
    ]
    for r, (text, font) in enumerate(rows, start=1):
        info.cell(row=r, column=1, value=text).font = font or FONT
    example = ["T00042", "(conversation)", "invoice_blocked_in_matching", "coach_users", "", "handled_well",
               "price difference agreed with supplier"]
    for c, (head, val) in enumerate(zip(["ticket_id", "conversation"] + INPUT_COLUMNS, example), start=1):
        info.cell(row=15, column=c, value=head).font = BOLD
        info.cell(row=16, column=c, value=val).font = FONT
    info.cell(row=18, column=1, value="Progress (tickets with a cause filled in):").font = BOLD
    last = len(chosen) + 1
    info.cell(row=18, column=3, value=f"=COUNTA(Labels!D2:D{last})/{len(chosen)}").font = FONT
    info.cell(row=18, column=3).number_format = "0%"
    info.column_dimensions["A"].width = 30
    for col in "BCDEFG":
        info.column_dimensions[col].width = 24
    if theme_keys is None:
        info.cell(row=20, column=1, value="Note: no curated codebook yet, so theme_key is free text in this sheet.").font = FONT

    ws = wb.create_sheet("Labels")
    headers = ["ticket_id", "conversation (redacted)", "theme_key", "cause", "best_guess_if_unclear", "handling", "note"]
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font, cell.fill = BOLD, GREY
    for r, t in enumerate(chosen.itertuples(), start=2):
        ws.cell(row=r, column=1, value=t.ticket_id).font = FONT
        conv = ws.cell(row=r, column=2, value=prepared.thread_text(t, by_ticket[t.ticket_id]))
        conv.font, conv.alignment = FONT, Alignment(wrap_text=True, vertical="top")
        for c in range(3, 8):
            cell = ws.cell(row=r, column=c)
            cell.font, cell.fill = FONT, YELLOW
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    widths = {"A": 10, "B": 95, "C": 30, "D": 14, "E": 20, "F": 26, "G": 30}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C2"

    def dropdown(values, col):
        dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
        dv.error, dv.errorTitle = "Please choose a value from the list.", "Not an allowed label"
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{last}")
    if theme_keys and len(",".join(theme_keys)) < 250:   # Excel's limit for inline lists
        dropdown(theme_keys, "C")
    dropdown(CAUSES, "D")
    dropdown(CAUSES[:4], "E")
    dropdown(HANDLING, "F")

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(sheet_path)
    print(f"Created {sheet_path} with {len(chosen)} tickets ({mode} data).")


def import_labels():
    _, _, mode = prepared.load()
    sheet_path, out_path = paths(mode)
    ws = load_workbook(sheet_path)["Labels"]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        tid, _, theme, cause, guess, handling, note = (list(r) + [None] * 7)[:7]
        if tid and cause:
            rows.append({"ticket_id": tid, "theme_key": theme or "", "cause": cause,
                         "best_guess_if_unclear": guess or "", "handling": handling or "",
                         "note": note or "", "labelled_at": date.today().isoformat()})
    labels = pd.DataFrame(rows)
    problems = []
    if not labels.empty:
        problems += [f"{r.ticket_id}: unknown cause '{r.cause}'" for r in labels.itertuples() if r.cause not in CAUSES]
        problems += [f"{r.ticket_id}: unknown handling '{r.handling}'" for r in labels.itertuples() if r.handling not in HANDLING]
        problems += [f"{r.ticket_id}: 'unclear' needs a best guess" for r in labels.itertuples()
                     if r.cause == "unclear" and not r.best_guess_if_unclear]
    if problems:
        raise SystemExit("Please fix in the sheet:\n" + "\n".join(problems))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    labels.to_csv(out_path, index=False)
    print(f"Imported {len(labels)} hand labels to {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--import", dest="do_import", action="store_true")
    args = parser.parse_args()
    import_labels() if args.do_import else create()
