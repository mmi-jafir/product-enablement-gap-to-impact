"""
Plan step 10: the two one-page memos.

  deliverables/memo_head_of_product.pdf      what Product should fix first
  deliverables/memo_head_of_enablement.pdf   what Enablement should fix first,
                                             for customers and for Spendstone's own team

Every figure comes from backlog/evidence_packs.json and
deliverables/business_case.xlsx, so re-running this script after the AI
labels exist refreshes the numbers and rankings. The wording around the
numbers is written for the current results: reread it after a refresh.

Design: A4, IBM Plex Serif for running text and IBM Plex Sans for labels and
tables (open font licence, bundled in assets/fonts). Letterhead, ruled tables
without shading, decisions with owners and dates, a short method note.

Run from the repo root:  python 01_code_or_coach/step10_memos.py
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.fonts import addMapping

MODULE = Path(__file__).resolve().parent
OUT = MODULE / "deliverables"
FONTS = MODULE / "assets" / "fonts"
AUTHOR = "Md Muktadirul Islam Jafir"
AUTHOR_ROLE = "Product Enablement Analyst"
DATE = "12 January 2026"
DECIDE_BY = "23 January"

# ---------------------------------------------------------------------------
# Typography and colour
# ---------------------------------------------------------------------------
def register_fonts():
    files = {"Serif": "IBMPlexSerif-Regular", "Serif-Italic": "IBMPlexSerif-Italic",
             "Serif-SemiBold": "IBMPlexSerif-SemiBold", "Sans": "IBMPlexSans-Regular",
             "Sans-Medium": "IBMPlexSans-Medium", "Sans-SemiBold": "IBMPlexSans-SemiBold"}
    try:
        for name, f in files.items():
            pdfmetrics.registerFont(TTFont(name, str(FONTS / f"{f}.ttf")))
        addMapping("Serif", 0, 0, "Serif")
        addMapping("Serif", 1, 0, "Serif-SemiBold")
        addMapping("Serif", 0, 1, "Serif-Italic")
        addMapping("Serif", 1, 1, "Serif-SemiBold")
        return {k: k for k in files}
    except Exception:   # fonts missing: fall back to the PDF standard fonts
        return {"Serif": "Times-Roman", "Serif-Italic": "Times-Italic", "Serif-SemiBold": "Times-Bold",
                "Sans": "Helvetica", "Sans-Medium": "Helvetica", "Sans-SemiBold": "Helvetica-Bold"}


F = register_fonts()
INK = colors.HexColor("#1B1F24")
MUTED = colors.HexColor("#5F6670")
RULE = colors.HexColor("#C9CDD2")
BRAND = colors.HexColor("#0E4D5C")      # Spendstone deep teal

BODY = ParagraphStyle("body", fontName=F["Serif"], fontSize=9.6, leading=13.6, textColor=INK, spaceAfter=4)
SUBJECT = ParagraphStyle("subject", fontName=F["Serif-SemiBold"], fontSize=11.2, leading=14.6, textColor=INK)
LABEL = ParagraphStyle("label", fontName=F["Sans-Medium"], fontSize=8, leading=14.6, textColor=MUTED)
VALUE = ParagraphStyle("value", fontName=F["Serif"], fontSize=9.8, leading=14.6, textColor=INK)
HEAD = ParagraphStyle("head", fontName=F["Sans-SemiBold"], fontSize=9.2, leading=12, textColor=BRAND,
                      spaceBefore=8, spaceAfter=3)
TH = ParagraphStyle("th", fontName=F["Sans-Medium"], fontSize=7.4, leading=9.2, textColor=MUTED)
TH_R = ParagraphStyle("thr", parent=TH, alignment=TA_RIGHT)
TD = ParagraphStyle("td", fontName=F["Sans"], fontSize=8.5, leading=11, textColor=INK)
TD_R = ParagraphStyle("tdr", parent=TD, alignment=TA_RIGHT)
NOTE_HEAD = ParagraphStyle("nh", fontName=F["Sans-Medium"], fontSize=7.4, leading=10, textColor=MUTED, spaceBefore=8)
NOTE = ParagraphStyle("note", fontName=F["Serif"], fontSize=7.8, leading=10.6, textColor=MUTED)
NUM = ParagraphStyle("num", fontName=F["Sans-SemiBold"], fontSize=9.4, leading=14.2, textColor=BRAND)
DUE = ParagraphStyle("due", fontName=F["Sans"], fontSize=7.8, leading=14.2, textColor=MUTED, alignment=TA_RIGHT)

WIDTH = 161.7   # mm usable: 166 mm between the margins, minus the frame's 6 pt padding on each side


def t(s):
    """Typographic apostrophes for printed text."""
    return s.replace("'", "\u2019")


def k(x, d=0):
    """Euros in thousands: 16490 -> '€16k' (or '€16.5k' with d=1)."""
    return f"€{x / 1000:,.{d}f}k"


# ---------------------------------------------------------------------------
# Page furniture: letterhead and footer, drawn on every page
# ---------------------------------------------------------------------------
def page(canvas, doc):
    w, h = A4
    left, right = 22 * mm, w - 22 * mm
    top = h - 16 * mm
    canvas.saveState()
    # Wordmark: a small square mark and the company name
    canvas.setFillColor(BRAND)
    canvas.rect(left, top - 3.2 * mm, 3.2 * mm, 3.2 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.rect(left + 1.6 * mm, top - 3.2 * mm, 1.6 * mm, 1.6 * mm, stroke=0, fill=1)
    canvas.setFillColor(INK)
    canvas.setFont(F["Sans-SemiBold"], 12.5)
    canvas.drawString(left + 5.2 * mm, top - 3.0 * mm, "Spendstone")
    canvas.setFont(F["Sans"], 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(right, top - 2.8 * mm, "Memorandum  |  Internal")
    canvas.setStrokeColor(INK)
    canvas.setLineWidth(0.6)
    canvas.line(left, top - 6.5 * mm, right, top - 6.5 * mm)
    # Footer
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.4)
    canvas.line(left, 15 * mm, right, 15 * mm)
    canvas.setFont(F["Sans"], 7)
    canvas.drawString(left, 11 * mm, "Spendstone GmbH, Munich. Spendstone is a fictional company and all data is synthetic.")
    canvas.drawRightString(right, 11 * mm, f"Page {doc.page} of 1")
    canvas.restoreState()


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def header(to, subject):
    rows = [("To", to), ("From", f"{AUTHOR}, {AUTHOR_ROLE}"), ("Date", DATE)]
    data = [[Paragraph(a, LABEL), Paragraph(t(b), VALUE)] for a, b in rows]
    data.append([Paragraph("Subject", LABEL), Paragraph(t(subject), SUBJECT)])
    tbl = Table(data, colWidths=[22 * mm, (WIDTH - 22) * mm])
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5),
        ("TOPPADDING", (0, 3), (-1, 3), 5),
        ("TOPPADDING", (0, 0), (0, 2), 1.9),        # lift labels onto the values' baseline
        ("TOPPADDING", (0, 3), (0, 3), 7.6),
        ("LINEBELOW", (0, 3), (-1, 3), 0.4, RULE), ("BOTTOMPADDING", (0, 3), (-1, 3), 8)]))
    return [tbl, Spacer(1, 6)]


def table(head, rows, widths, numeric_from=1):
    data = [[Paragraph(t(h), TH_R if j >= numeric_from else TH) for j, h in enumerate(head)]]
    data += [[Paragraph(t(str(c)), TD_R if j >= numeric_from else TD) for j, c in enumerate(r)] for r in rows]
    tbl = Table(data, colWidths=[w * mm for w in widths])
    tbl.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.4, INK),
        ("LINEBELOW", (0, 1), (-1, -2), 0.25, RULE), ("LINEBELOW", (0, -1), (-1, -1), 0.8, INK),
        ("VALIGN", (0, 0), (-1, 0), "BOTTOM"), ("VALIGN", (0, 1), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return tbl


def decisions(items):
    """Numbered decisions: what, and by when."""
    data = [[Paragraph(str(i), NUM), Paragraph(t(what), BODY), Paragraph(t(when), DUE)]
            for i, (what, when) in enumerate(items, start=1)]
    tbl = Table(data, colWidths=[7 * mm, (WIDTH - 37) * mm, 30 * mm])
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("LINEBELOW", (0, 0), (-1, -2), 0.25, RULE)]))
    return tbl


def p(text):
    return Paragraph(t(text), BODY)


def method_note(source, extra=""):
    labels = ("the answer key, so they show what a perfect classifier would find (the AI-labelled version "
              "follows)" if "answer key" in source.lower() else f"the {source}")
    return [Paragraph("Note on method", NOTE_HEAD), Paragraph(t(
        f"The analysis covers 1,000 support tickets from 2025, each labelled for theme, cause and handling under one shared rule. "
        f"Labels here come from {labels}. Cost rates and scenarios are in business_case.xlsx. Percentages exclude "
        f"tickets whose cause is unclear. {extra}"), NOTE)]


def build(path, story):
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm,
                            topMargin=28 * mm, bottomMargin=20 * mm, title=path.stem.replace("_", " ").title(),
                            author=AUTHOR, subject="Spendstone support analysis 2025")
    doc.build(story, onFirstPage=page, onLaterPages=page)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load():
    packs = json.loads((MODULE / "backlog" / "evidence_packs.json").read_text(encoding="utf-8"))
    ws = load_workbook(MODULE / "deliverables" / "business_case.xlsx", data_only=True)["Business case"]
    bc = {}
    for r in range(4, ws.max_row + 1):
        name = ws[f"A{r}"].value
        if name and name != "Total" and ws[f"H{r}"].value is not None:
            bc[name] = {"tickets": ws[f"B{r}"].value, "cost": ws[f"H{r}"].value, "code_share": ws[f"I{r}"].value,
                        "coach_share": ws[f"J{r}"].value, "product": ws[f"K{r}"].value,
                        "enablement": ws[f"L{r}"].value, "savings": ws[f"O{r}"].value, "flag": ws[f"Q{r}"].value or ""}
    if not bc:
        raise SystemExit("business_case.xlsx has no calculated values: open it in Excel, save, and run again.")
    # Tag reliability: the same check as notebooks/02_evaluate.ipynb, on all tickets
    sys.path.insert(0, str(MODULE))
    from src.evaluate import tag_reliability
    gen = MODULE / "data_generation"
    sk = pd.read_csv(gen / "work" / "ticket_skeletons.csv", keep_default_na=False)
    themes = pd.read_csv(MODULE.parent / "spendstone_world" / "master_data" / "themes.csv")
    tags = tag_reliability(sk.rename(columns={"visible_tags": "tags"}), sk[["ticket_id", "theme_id"]],
                           pd.read_csv(gen / "tag_vocabulary.csv"))
    tags["theme"] = tags.theme_id.map(dict(zip(themes.theme_id, themes.theme_name)))
    bad = tags.tag_status != "correct"
    packs["tags"] = {"bad_share": bad.mean(),
                     "worst": bad.groupby(tags.theme).mean().sort_values(ascending=False).head(2).to_dict()}
    return packs, bc


def wilson(p_hat, n, z=1.96):
    """95% range for a share measured on a small sample."""
    centre = (p_hat + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p_hat * (1 - p_hat) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


SHORT = {  # how the themes are referred to in running text
    "E-invoice (XRechnung/ZUGFeRD) is rejected": "e-invoice validation",
    "Invoice data read wrongly (amount, VAT, date)": "invoice reading",
    "SAP connector sync errors": "the SAP connector",
    "Duplicate invoice not detected, or wrongly flagged": "duplicate detection",
    "Invoice blocked in matching": "blocked invoices",
    "New approval rules editor is confusing": "the new approval rules editor",
    "Approval stuck, approver is away": "approvals that stall while the approver is away",
}


def join(names):
    names = [SHORT.get(n, n.lower()) for n in names]
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]


# ===========================================================================
# Memo 1: Head of Product
# ===========================================================================
def product_memo(packs, bc):
    T = packs["themes"]
    ranked = sorted(bc.items(), key=lambda kv: -kv[1]["product"])
    top = [kv for kv in ranked if not kv[1]["flag"]][:4]
    total = sum(v["product"] for v in bc.values())
    top_value = sum(v["product"] for _, v in top)
    top_savings = sum(v["savings"] for _, v in top)
    lead = top[0][0]
    ei, sap = T[top[0][0]], T["SAP connector sync errors"]
    editor = next((n for n, v in bc.items() if v["flag"]), None)
    tg = packs["tags"]
    (w1, s1), (w2, s2) = tg["worst"].items()

    story = header("Head of Product",
                   f"Four product faults account for {top_value / total:.0%} of the cost that product fixes can "
                   f"address, and {SHORT[lead]} should come first")

    story += [Paragraph("Summary", HEAD), p(
        f"Product fixes could address about {k(total)} a year of support cost and revenue at risk. "
        f"Of that, {k(top_value)} comes from {join([n for n, _ in top])}. Engineering has confirmed bugs "
        f"in all four, and fixing them would save about {k(top_savings)} a year in our base case. "
        f"I would keep the approval rules editor out of the first quarter. It works as designed and admins struggle "
        f"with it anyway, so Enablement will try better guidance first and we can look at the results together in July.")]

    story += [Paragraph("Product fixes ranked by value", HEAD),
              table(["Theme", "Tickets 2025", "Caused by a fault", "Yearly value", "Base-case saving"],
                    [[n, v["tickets"], f"{v['code_share']:.0%}", k(v["product"], 1), k(v["savings"], 1)]
                     for n, v in top], [70, 20, 24, 22.7, 25])]

    story += [Paragraph("Evidence behind the ranking", HEAD), p(
        f"E-invoice rejections began with the launch on 3 March and were highest in that month. Every one of the "
        f"{ei['bugs_confirmed']} escalations to engineering turned out to be a bug, and "
        f"{ei['who_asks'].get('supplier', 0) / ei['tickets']:.0%} of these tickets come from our clients' suppliers, "
        f"so the failures are visible well beyond the client's own finance team."),
        p(f"The SAP connector has produced {sap['tickets']} tickets since its release on 1 September. At 15 a month "
          f"that is the highest rate of any theme, and satisfaction on these tickets is "
          f"{abs(sap['satisfaction_vs_all']):.1f} points below average. Another "
          f"{sap['causes'].get('coach_team', 0)} tickets in this theme go back to setup errors during onboarding, "
          f"which Enablement is taking on.")]
    if editor:
        ed = T[editor]
        story += [p(
            f"The approval rules editor has generated {ed['tickets']} tickets since the redesign in June. In "
            f"{ed['causes'].get('coach_users', 0) / ed['tickets']:.0%} of them the admin did not know how to do "
            f"something the help article already explains, and satisfaction is "
            f"{abs(ed['satisfaction_vs_all']):.1f} points below average.")]

    same = round(s1, 2) == round(s2, 2)
    worst = (f"half for both {SHORT.get(w1, w1.lower())} and {SHORT.get(w2, w2.lower())}" if same
             else f"{s1:.0%} for {SHORT.get(w1, w1.lower())} and {s2:.0%} for {SHORT.get(w2, w2.lower())}")
    story += [Paragraph("Ticket tags are not a reliable basis for planning", HEAD), p(
        f"Support agents tag every ticket by hand, and {tg['bad_share']:.0%} of those tags are wrong or missing, "
        f"rising to {worst}. A ranking built on tag counts would differ from the one above, which is why I used "
        f"labels applied under a single shared rule instead.")]

    story += [Paragraph("Decisions needed", HEAD), decisions([
        ("Add user stories US-1 to US-4 (backlog/user_stories.md) to first-quarter planning, starting with "
         "e-invoice validation.", f"By {DECIDE_BY}"),
        ("Review the approval rules editor with Enablement using April to June ticket data, and decide whether "
         "it needs a redesign.", "July 2026"),
    ])]
    story += method_note(packs["source"])
    return story


# ===========================================================================
# Memo 2: Head of Enablement
# ===========================================================================
def enablement_memo(packs, bc):
    T, X = packs["themes"], packs["across_themes"]
    top = sorted(bc.items(), key=lambda kv: -kv[1]["enablement"])[:3]
    top_value = sum(v["enablement"] for _, v in top)
    top_savings = sum(v["savings"] for _, v in top)
    gap = max(T, key=lambda n: T[n]["bot_couldnt_answer"])
    all_gap = sum(T[n]["bot_couldnt_answer"] for n in T)
    groups = {g["group"]: g for g in X["wrong_answers_by_experience_group"]}
    new, mid, old = groups["0-3 months"], groups["3-12 months"], groups["12+ months"]
    lo, hi = wilson(new["wrong_answer_rate"], new["tickets"])
    nw = X["new_agent_wrong_answers_by_theme"]
    ue = X["unnecessary_escalations_by_theme"]
    matching = "Invoice blocked in matching"
    words = {3: "Three", 2: "Two", 4: "Four"}

    story = header("Head of Enablement",
                   f"{words.get(len(top), len(top))} knowledge gaps cost about {k(top_value)} a year, and one of "
                   f"them exists only because a help article is missing")

    story += [Paragraph("Summary", HEAD), p(
        f"Better knowledge could address about {k(top_value)} a year across three customer themes "
        f"({join([n for n, _ in top])}). Closing them would save about {k(top_savings)} a year in our base case. "
        f"Inside our own team, new support agents give far more wrong answers than their colleagues, and setup "
        f"errors made during onboarding surface in clients' first three months. Briefs for all five are ready, and "
        f"drafting can start once you approve them.")]

    story += [Paragraph("Customer knowledge gaps ranked by value", HEAD),
              table(["Theme", "Tickets 2025", "Caused by missing know-how", "Bot resolves", "Yearly value"],
                    [[n, v["tickets"], f"{v['coach_share']:.0%}", f"{T[n]['bot_resolution_rate']:.0%}",
                      k(v["enablement"], 1)] for n, v in top], [66, 20, 30.7, 22, 23])]

    story += [Spacer(1, 4), p(
        f"Approvals stall most often in July and August, when approvers are on holiday. We have no help article "
        f"on substitutes or reassignment, so the bot could not answer in {T[gap]['bot_couldnt_answer']} of these "
        f"{T[gap]['tickets']} tickets, about half of all the conversations it handed over for lack of content "
        f"({all_gap} in total). Blocked invoices are a different case. The article exists, but it explains how "
        f"tolerances work rather than what to do next, and the bot resolves only "
        f"{T[matching]['bot_resolution_rate']:.0%} of these chats.")]

    story += [Paragraph("Patterns in our own team, by experience group", HEAD), p(
        f"Agents in their first three months answered {new['wrong_answer_rate']:.0%} of tickets wrongly, compared "
        f"with {mid['wrong_answer_rate']:.0%} for agents with three to twelve months' experience and "
        f"{old['wrong_answer_rate']:.0%} for longer-serving colleagues. The figure for new agents rests on "
        f"{new['tickets']} tickets, so the true rate could lie anywhere between about {lo:.0%} and {hi:.0%}, which "
        f"is still well above the other groups. Of their {sum(nw.values())} wrong answers, {nw.get(matching, 0)} "
        f"were about blocked invoices, the same theme behind "
        f"{ue.get(matching, 0) / sum(ue.values()):.0%} of unnecessary escalations to engineering."),
        p(f"Setup errors follow onboarding closely. Of the {X['coach_team_tickets']} tickets caused by setup "
          f"mistakes, {X['coach_team_in_first_90_days']:.0%} arrived in a client's first 90 days, against "
          f"{X['other_tickets_in_first_90_days']:.0%} of all other tickets, and "
          f"{X['early_coach_team_from_junior_onboardings']:.0%} of those early tickets come from clients onboarded "
          f"by consultants in their first year.")]

    story += [Paragraph("Decisions needed", HEAD), decisions([
        ("Approve the content plan in briefs EB-1 to EB-3, with the article on absent approvers live before the "
         "summer peak.", f"By {DECIDE_BY}"),
        ("Ask the support lead to add matching training to new agents' first week (brief EB-T1).", "From February"),
        ("Ask the head of implementation to pilot the go-live checklist on new onboardings (brief EB-T2) and "
         "report back on the first results.", "Review in May"),
    ])]
    story += method_note(packs["source"], "People data is reported by experience group only, never by individual.")
    return story


def main():
    packs, bc = load()
    OUT.mkdir(exist_ok=True)
    for name, story in [("memo_head_of_product", product_memo(packs, bc)),
                        ("memo_head_of_enablement", enablement_memo(packs, bc))]:
        build(OUT / f"{name}.pdf", story)
        print(f"Saved {OUT / (name + '.pdf')}")


if __name__ == "__main__":
    main()
