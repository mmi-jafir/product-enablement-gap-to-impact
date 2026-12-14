"""
Plan step 8: prioritise the themes and build the business case.

Turns the labelled tickets into deliverables/business_case.xlsx, a live Excel
model. Every number in it is a formula that traces back to two places:

  Theme data    counts per theme, prepared here from the labelled tickets
  Assumptions   cost rates and scenario rates (low / base / high), each with
                its reasoning, all editable

For each theme the model works out what the problem costs a year (support
time, engineering escalations, bot conversations) plus the revenue at risk
from unhappy clients, splits that between Product (Code causes) and
Enablement (Coach causes), and estimates savings in three scenarios.

Which labels are used:
  - AI labels (latest prompt version) once step 6 has run;
  - until then the answer key, clearly marked as the "perfect classifier"
    view, so the model's logic can be checked today.

Run from the repo root:  python 01_code_or_coach/step8_business_case.py
"""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill

MODULE = Path(__file__).resolve().parent
REPO = MODULE.parent
OUT = MODULE / "deliverables" / "business_case.xlsx"
LOW_CSAT = 2   # a satisfaction score of 2 or lower counts as a bad experience

ARIAL = dict(name="Arial", size=10)
BLACK, BLUE, BOLD = Font(**ARIAL), Font(**ARIAL, color="0000FF"), Font(**ARIAL, bold=True)
TITLE = Font(name="Arial", size=14, bold=True)
GREY_TEXT = Font(**ARIAL, color="808080", italic=True)
YELLOW = PatternFill("solid", start_color="FFFF00")
HEADER = PatternFill("solid", start_color="D9E1F2")
EUR, PCT, NUM, DEC = '€#,##0;(€#,##0);"-"', '0%;(0%);"-"', '#,##0;(#,##0);"-"', '0.00'


# ===========================================================================
# 1. Labelled tickets -> one row per theme
# ===========================================================================
def labelled_tickets():
    """Ticket facts plus labels, and a note on where the labels come from."""
    gen = MODULE / "data_generation"
    tickets = pd.read_csv(gen / "work" / "ticket_skeletons.csv", keep_default_na=False)
    clients = pd.read_csv(REPO / "spendstone_world" / "master_data" / "clients.csv")
    themes = pd.read_csv(REPO / "spendstone_world" / "master_data" / "themes.csv")
    tickets = tickets.merge(clients[["client_id", "contract_value_eur"]], on="client_id")
    tickets["csat"] = pd.to_numeric(tickets.csat, errors="coerce")

    ai_files = sorted((MODULE / "data" / "ai").glob("ai_labels_v*.jsonl"))
    if ai_files:
        rows = [json.loads(l) for l in ai_files[-1].read_text(encoding="utf-8").splitlines() if l]
        ai = pd.DataFrame(rows).rename(columns={"item_id": "ticket_id"})
        codebook = pd.read_csv(MODULE / "codebook" / "codebook.csv")
        names = dict(zip(codebook.theme_key, codebook.name))
        names["none_of_these"] = "None of these"
        tickets = tickets.drop(columns=["theme_id", "cause", "handling"]).merge(
            ai[["ticket_id", "theme_key", "cause", "handling"]], on="ticket_id")
        tickets["theme"] = tickets.theme_key.map(names)
        # An article "exists" for a theme if the bot cites one in most of its conversations
        bot = tickets[tickets.handled_by != "agent_only"]
        cites = bot.groupby("theme").content_id_cited.apply(lambda s: (s != "").mean())
        has_article = (cites > 0.5).astype(int)
        source = f"AI labels ({ai_files[-1].stem.split('_')[-1]}, Claude Haiku 5.5)"
    else:
        tickets["theme"] = tickets.theme_id.map(dict(zip(themes.theme_id, themes.theme_name)))
        has_article = (themes.set_index("theme_name").content_id.fillna("") != "").astype(int)
        source = "Answer key: the 'perfect classifier' view. Refresh with AI labels once step 6 has run."
    return tickets, has_article, source


def unhappy_revenue_once(tickets):
    """Revenue of clients with at least one bad experience, each client counted once."""
    return int(tickets[tickets.csat <= LOW_CSAT].drop_duplicates("client_id").contract_value_eur.sum())


def theme_table(tickets, has_article):
    rows = []
    for theme, g in tickets.groupby("theme"):
        agent = g.handled_by != "bot_only"
        unhappy = g[g.csat <= LOW_CSAT].drop_duplicates("client_id")
        rows.append({
            "Theme": theme, "Tickets": len(g),
            "Code": (g.cause == "code").sum(), "Coach team": (g.cause == "coach_team").sum(),
            "Coach users": (g.cause == "coach_users").sum(), "Other": (g.cause == "other").sum(),
            "Unclear": (g.cause == "unclear").sum(),
            "Tickets with an agent": agent.sum(), "Agent minutes": int(g.handle_minutes.sum()),
            "Escalations": (g.escalated == "yes").sum(),
            "Unnecessary escalations": (g.handling == "unnecessary_escalation").sum(),
            "Bot conversations": (g.handled_by != "agent_only").sum(),
            "Solved by bot alone": (g.handled_by == "bot_only").sum(),
            "Bot couldn't answer": (g.handling == "bot_couldnt_answer").sum(),
            "Wrong answers (agent)": (g.handling == "wrong_answer_agent").sum(),
            "Wrong answers (bot)": (g.handling == "wrong_answer_bot").sum(),
            "Avg satisfaction": round(g.csat.mean(), 2) if g.csat.notna().any() else None, "Satisfaction responses": int(g.csat.notna().sum()),
            "Revenue of unhappy clients €": int(unhappy.contract_value_eur.sum()),
            "Help article exists": int(has_article.get(theme, 0)),
            "German share": round((g.language == "de").mean(), 2),
        })
    table = pd.DataFrame(rows)
    # Order rows by the cost of the problem under the base assumptions, so the chart reads as a
    # ranking. (Order only: every number in the workbook is still a formula.)
    estimate = (table["Agent minutes"] / 60 * 52 + table["Escalations"] * 1.5 * 85
                + table["Bot conversations"] * 0.15 + table["Revenue of unhappy clients €"] * 0.03)
    return table.assign(_order=estimate).sort_values("_order", ascending=False).drop(columns="_order").reset_index(drop=True)


# ===========================================================================
# 2. The workbook
# ===========================================================================
def cell(ws, ref, value, font=BLACK, fmt=None, fill=None, comment=None):
    c = ws[ref]
    c.value, c.font = value, font
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if comment:
        c.comment = Comment(comment, "Business case")
    return c


def header_row(ws, row, headers, start_col=1):
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.font, c.fill = BOLD, HEADER
        c.alignment = Alignment(wrap_text=True, vertical="center")


FIXED = [  # row, label, value, unit, reasoning
    (5, "Volume multiplier", 1, "x", "The synthetic dataset has 1,000 tickets a year; a real company of Spendstone's size would have more. Set e.g. 5 to see the effect at a more realistic volume."),
    (6, "Support agent cost per hour", 52, "€", "Assumption: about €48k salary + 40% employer costs and overhead ≈ €67k a year, over about 1,300 productive hours (Munich)."),
    (7, "Engineering cost per hour", 85, "€", "Assumption: fully loaded cost of a software engineer in Munich."),
    (8, "Engineering hours per escalation", 1.5, "h", "Assumption: time to triage, reproduce and answer one Jira escalation."),
    (9, "Bot cost per conversation", 0.15, "€", "Assumption: AI model and platform cost per chat conversation."),
]
SCENARIOS = [  # row, label, low, base, high, reasoning
    (13, "Extra churn risk after a bad experience", 0.01, 0.03, 0.06, "Assumption: share of an unhappy client's yearly revenue at risk. Unhappy = at least one ticket on this theme with satisfaction of 2 or lower."),
    (14, "Tickets prevented by a product fix (Code)", 0.50, 0.70, 0.90, "Assumption: a fix rarely removes every ticket; some customers still ask."),
    (15, "Tickets prevented by better onboarding (Coach team)", 0.30, 0.50, 0.70, "Assumption: only future onboardings benefit, so the effect builds up over time."),
    (16, "Tickets deflected by better content and bot (Coach users)", 0.20, 0.35, 0.50, "Assumption: help-content benchmarks vary widely; the base case is deliberately cautious."),
]
DATA_FIRST = 4   # first data row on 'Theme data' and 'Business case'


def build(themes, source, unhappy_once):
    wb = Workbook()
    n = len(themes)
    last = DATA_FIRST + n - 1
    total = last + 1

    # ---------------- README ----------------
    ws = wb.active
    ws.title = "README"
    lines = [
        ("Spendstone · Code or Coach · Business case", TITLE),
        ("", None),
        (f"Data source: {source}", BOLD),
        ("Synthetic data for a fictional company. The patterns were designed on purpose; the model shows the method.", GREY_TEXT),
        ("", None),
        ("What this model answers", BOLD),
        ("For each ticket theme: what does the problem cost a year, who should fix it (Product or Enablement), and what could a fix save?", None),
        ("", None),
        ("Sheets", BOLD),
        ("Summary: the headline numbers and the top priorities for Product and for Enablement.", None),
        ("Business case: the calculation for every theme. All formulas.", None),
        ("Theme data: counts per theme from the labelled tickets (prepared by step8_business_case.py).", None),
        ("Assumptions: every rate the model uses, with its reasoning. Change them to test the results.", None),
        ("", None),
        ("Colour code", BOLD),
        ("Blue text: inputs (data or assumptions). Black text: formulas. Yellow fill: key scenario assumptions.", None),
        ("", None),
        ("How a theme's value is split", BOLD),
        ("The share of its tickets caused by Code goes to Product; the share caused by Coach team or Coach users goes to Enablement. 'Other' and 'Unclear' are left out.", None),
        ("", None),
        ("Caveat", BOLD),
        ("Per theme, a client counts once per theme. The headline counts each unhappy client once overall. Savings per theme are added up, so their revenue part may overlap slightly.", None),
    ]
    for r, (text, font) in enumerate(lines, start=1):
        cell(ws, f"A{r}", text, font or BLACK)
    ws.column_dimensions["A"].width = 130

    # ---------------- Assumptions ----------------
    ws = wb.create_sheet("Assumptions")
    cell(ws, "A1", "Assumptions", TITLE)
    cell(ws, "A2", "Edit the blue cells. Every formula in the model reads from this sheet.", GREY_TEXT)
    header_row(ws, 4, ["Fixed input", "", "Value", "Unit", "Reasoning"])
    for r, label, val, unit, why in FIXED:
        cell(ws, f"A{r}", label)
        cell(ws, f"C{r}", val, BLUE)
        cell(ws, f"D{r}", unit)
        cell(ws, f"E{r}", why, GREY_TEXT)
    ws["C5"].number_format = '0.0"x"'
    ws["C6"].number_format = ws["C7"].number_format = '€#,##0'
    ws["C8"].number_format = '0.0'
    ws["C9"].number_format = '€0.00'
    header_row(ws, 12, ["Scenario input", "Low", "Base", "High", "Reasoning"])
    for r, label, lo, base, hi, why in SCENARIOS:
        cell(ws, f"A{r}", label)
        for col, v in zip("BCD", (lo, base, hi)):
            cell(ws, f"{col}{r}", v, BLUE, PCT, YELLOW)
        cell(ws, f"E{r}", why, GREY_TEXT)
    for col, w in {"A": 52, "B": 10, "C": 10, "D": 10, "E": 120}.items():
        ws.column_dimensions[col].width = w

    # ---------------- Theme data ----------------
    ws = wb.create_sheet("Theme data")
    cell(ws, "A1", "Theme data (one row per theme, 2025)", TITLE)
    cell(ws, "A2", f"Prepared by step8_business_case.py from: {source}", GREY_TEXT)
    header_row(ws, 3, list(themes.columns))
    for i, row in themes.iterrows():
        r = DATA_FIRST + i
        for j, (col, v) in enumerate(row.items(), start=1):
            c = ws.cell(row=r, column=j, value=v.item() if hasattr(v, "item") else v)
            c.font = BLUE if j > 1 else BLACK
            c.number_format = (EUR if col.endswith("€") else PCT if col == "German share"
                               else DEC if col == "Avg satisfaction" else NUM)
    cell(ws, f"A{total}", "Total", BOLD)
    for j, col in enumerate(themes.columns[1:], start=2):
        L = ws.cell(row=3, column=j).column_letter
        if col == "Avg satisfaction":
            f = f"=SUMPRODUCT({L}{DATA_FIRST}:{L}{last},R{DATA_FIRST}:R{last})/SUM(R{DATA_FIRST}:R{last})"
            fmt = DEC
        elif col in ("Help article exists", "German share"):
            continue
        else:
            f, fmt = f"=SUM({L}{DATA_FIRST}:{L}{last})", EUR if col.endswith("€") else NUM
        cell(ws, f"{L}{total}", f, Font(**ARIAL, bold=True), fmt)
    cell(ws, f"A{total + 2}", "Revenue of unhappy clients, each client counted once (for the headline)", BOLD)
    cell(ws, f"S{total + 2}", unhappy_once, BLUE, EUR,
         comment="The per-theme figures above count a client once per theme; a client unhappy in two themes appears twice in their sum.")
    ws.column_dimensions["A"].width = 52
    for j in range(2, len(themes.columns) + 1):
        ws.column_dimensions[ws.cell(row=3, column=j).column_letter].width = 13
    ws.row_dimensions[3].height = 42
    ws.freeze_panes = "B4"

    # ---------------- Business case ----------------
    ws = wb.create_sheet("Business case")
    cell(ws, "A1", "Business case per theme (yearly)", TITLE)
    cell(ws, "A2", "All formulas. Costs use Assumptions!C5:C9; scenarios use Assumptions!B13:D16.", GREY_TEXT)
    heads = ["Theme", "Tickets", "Support time €", "Escalations €", "Bot €", "Yearly support cost €",
             "Revenue at risk € (base)", "Cost of the problem €", "Product share", "Enablement share",
             "Product priority €", "Enablement priority €", "Preventable tickets (base)",
             "Savings € (low)", "Savings € (base)", "Savings € (high)", "Flag", "Rank",
             "sort helper (Product)", "sort helper (Enablement)"]
    header_row(ws, 3, heads)
    D = "'Theme data'!"
    A = "Assumptions!"
    for i in range(n):
        r = DATA_FIRST + i
        known = f"({D}B{r}-{D}G{r})"   # tickets minus Unclear
        f = {
            "A": f"={D}A{r}", "B": f"={D}B{r}",
            "C": f"={D}I{r}/60*{A}$C$6*{A}$C$5",
            "D": f"={D}J{r}*{A}$C$8*{A}$C$7*{A}$C$5",
            "E": f"={D}L{r}*{A}$C$9*{A}$C$5",
            "F": f"=SUM(C{r}:E{r})",
            "G": f"={D}S{r}*{A}$C$13",
            "H": f"=F{r}+G{r}",
            "I": f"=IF({known}>0,{D}C{r}/{known},0)",
            "J": f"=IF({known}>0,({D}D{r}+{D}E{r})/{known},0)",
            "K": f"=H{r}*I{r}", "L": f"=H{r}*J{r}",
            "M": f"={D}C{r}*{A}$C$14+{D}D{r}*{A}$C$15+{D}E{r}*{A}$C$16",
            "Q": (f"=IF(AND({D}T{r}=1,{D}E{r}/{D}B{r}>0.5,{D}Q{r}<{D}$Q${total}-0.3),"
                  f"\"Coach now, Code later\",\"\")"),
            "R": f"=RANK(H{r},$H${DATA_FIRST}:$H${last})",
            "S": f"=K{r}+ROW()/1000000", "T": f"=L{r}+ROW()/1000000",
        }
        for col, s in zip("NOP", "BCD"):   # savings in each scenario
            f[col] = (f"=IF($B{r}>0,({D}$C{r}*{A}{s}$14+{D}$D{r}*{A}{s}$15+{D}$E{r}*{A}{s}$16)/$B{r}"
                      f"*($F{r}+{D}$S{r}*{A}{s}$13),0)")
        for col, formula in f.items():
            fmt = (NUM if col in "BMR" else PCT if col in "IJ" else None if col == "Q"
                   else '0.00' if col in "ST" else EUR)
            cell(ws, f"{col}{r}", formula, BLACK if col not in "ST" else GREY_TEXT, fmt)
    cell(ws, f"A{total}", "Total", BOLD)
    for col in "BCDEFGHKLMNOP":
        cell(ws, f"{col}{total}", f"=SUM({col}{DATA_FIRST}:{col}{last})", Font(**ARIAL, bold=True),
             NUM if col in "BM" else EUR)
    ws.column_dimensions["A"].width = 52
    for col in "BCDEFGHIJKLMNOPQRST":
        ws.column_dimensions[col].width = 14
    ws.column_dimensions["Q"].width = 22
    ws.row_dimensions[3].height = 42
    ws.freeze_panes = "B4"

    # ---------------- Summary ----------------
    ws = wb.create_sheet("Summary", 1)
    B = "'Business case'!"
    cell(ws, "A1", "Summary: what the problems cost, and who should fix them", TITLE)
    cell(ws, "A2", f"Data source: {source}", GREY_TEXT)
    header_row(ws, 4, ["Headline (per year)", "Low", "Base", "High"])
    once = f"'Theme data'!$S${total + 2}"
    for col, s, save in zip("BCD", "BCD", "NOP"):
        cell(ws, f"{col}5", f"={B}$B${total}", BLACK, NUM)
        cell(ws, f"{col}6", f"={B}$F${total}", BLACK, EUR)
        cell(ws, f"{col}7", f"={once}*Assumptions!{s}$13", BLACK, EUR)
        cell(ws, f"{col}8", f"={col}6+{col}7", Font(**ARIAL, bold=True), EUR)
        cell(ws, f"{col}9", f"={B}{save}{total}", Font(**ARIAL, bold=True), EUR)
        cell(ws, f"{col}10", f"=IF({col}8>0,{col}9/{col}8,0)", BLACK, PCT)
    for k, label in enumerate(["Tickets", "Support cost (time, escalations, bot)",
                               "Revenue at risk (unhappy clients, each counted once)", "Cost of the problems",
                               "Savings if every theme is fixed", "Savings as share of the cost"], start=5):
        cell(ws, f"A{k}", label)
    cell(ws, "A11", "Scenarios change the churn risk and how many tickets a fix prevents (see Assumptions).", GREY_TEXT)

    def top5(start_row, title, helper, value_col, share_col, share_label):
        header_row(ws, start_row, [title, "Priority €", share_label, "Savings € (base)", "Flag"])
        rng = lambda c: f"{B}${c}${DATA_FIRST}:${c}${last}"
        for k in range(1, 6):
            r = start_row + k
            match = f"MATCH(LARGE({rng(helper)},{k}),{rng(helper)},0)"
            cell(ws, f"A{r}", f"=INDEX({rng('A')},{match})")
            cell(ws, f"B{r}", f"=INDEX({rng(value_col)},{match})", BLACK, EUR)
            cell(ws, f"C{r}", f"=INDEX({rng(share_col)},{match})", BLACK, PCT)
            cell(ws, f"D{r}", f"=INDEX({rng('O')},{match})", BLACK, EUR)
            cell(ws, f"E{r}", f"=INDEX({rng('Q')},{match})")
    top5(14, "Top 5 for Product (Code)", "S", "K", "I", "Code share")
    top5(22, "Top 5 for Enablement (Coach)", "T", "L", "J", "Coach share")
    cell(ws, "A29", "Priority € = the theme's cost of the problem × the share of its tickets that this team can prevent.", GREY_TEXT)
    for col, w in {"A": 56, "B": 16, "C": 16, "D": 18, "E": 24}.items():
        ws.column_dimensions[col].width = w

    chart = BarChart()
    chart.type = "bar"
    chart.title = "Cost of the problem per theme (€ per year)"
    chart.y_axis.title = "€ per year"
    data = Reference(wb["Business case"], min_col=8, min_row=3, max_row=last)
    cats = Reference(wb["Business case"], min_col=1, min_row=DATA_FIRST, max_row=last)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.legend = None
    chart.height, chart.width = 11, 22
    chart.roundedCorners = False
    chart.title.overlay = False
    chart.y_axis.title.overlay = False
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.x_axis.scaling.orientation = "maxMin"   # biggest theme at the top
    ws.add_chart(chart, "G4")

    for sheet in wb.worksheets:   # print and PDF export: landscape, one page wide
        sheet.page_setup.orientation = "landscape"
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = 1, 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    return OUT


if __name__ == "__main__":
    tickets, has_article, source = labelled_tickets()
    themes = theme_table(tickets, has_article)
    path = build(themes, source, unhappy_revenue_once(tickets))
    print(f"Saved {path} ({len(themes)} themes). Data source: {source}")
