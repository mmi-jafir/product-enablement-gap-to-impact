"""
Module 3 signature artifact: the one-page impact readout for Spendstone's
leadership.

  deliverables/impact_readout.pdf

Every figure comes from results/ (written by run_measurement.py), so
re-running both scripts refreshes the numbers. The wording around the numbers
is written for the current results: reread it after a refresh.

Design: imported from Module 1's memo script (01_code_or_coach/step10_memos.py),
so the readout looks exactly like the two Module 1 memos: A4, IBM Plex,
Spendstone teal, ruled tables, decisions with dates, a short method note.

Run from the repo root:
    python 03_proof_of_impact/run_measurement.py
    python 03_proof_of_impact/step_readout.py
"""
import sys
from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_code_or_coach"))
import step10_memos as memo  # Module 1's design: fonts, colours, letterhead, tables

memo.DATE = "13 July 2026"
DECIDE_BY = "24 July"
R = HERE / "results"
OUT = HERE / "deliverables"


def half_up(x):
    """Whole number, halves rounded away from zero (as Power BI and the HTML preview show it)."""
    from decimal import Decimal, ROUND_HALF_UP
    return int(Decimal(str(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def pct(x, sign=False):
    n = half_up(x * 100)
    return (("+" if n > 0 else "\u2212" if n < 0 else "") + f"{abs(n)}%") if sign else f"{n}%"


def load():
    res = {name: pd.read_csv(R / f"{name}.csv") for name in [
        "m2_fair_change", "m3_m5_bot_and_handling", "m6_training_waves", "m7_m8_adoption",
        "m9_content_reach", "context_client_activity"]}
    fair = res["m2_fair_change"].set_index("theme_id")
    bot = res["m3_m5_bot_and_handling"].set_index("theme")
    waves = res["m6_training_waves"]
    adopt = res["m7_m8_adoption"].set_index("what")
    reach = res["m9_content_reach"].set_index("content_id")
    activity = res["context_client_activity"].iloc[0]
    return fair, bot, waves, adopt, reach, activity


def readout():
    fair, bot, waves, adopt, reach, activity = load()
    th4, th3 = fair.loc["TH04"], fair.loc["TH03"]
    fair_w = waves[waves.comparison.str.startswith("fair")].set_index("status")
    naive_w = waves[waves.comparison.str.startswith("naive")].set_index("status")
    nudge = adopt.loc["nudge effect 2026 (A - B, randomised)"]
    naive_nudge = adopt.loc['naive "effect" (A 2026 - A 2025)'].adoption
    a26, b26 = adopt.loc["2026 group A"].adoption, adopt.loc["2026 group B"].adoption

    story = memo.header(
        "Leadership team (CEO, Heads of Product, Support and Enablement)",
        f"The new help content cut tickets on approvals by {pct(abs(th4.fair_change))} and on blocked invoices by "
        f"{pct(abs(th3.fair_change))}, once the general drop is taken out")

    story += [Paragraph("Summary", memo.HEAD), memo.p(
        f"In February and March we published content for two of January's three knowledge gaps. Tickets on both "
        f"themes fell in April to June, but part of that would have happened anyway: clients bought "
        f"{pct(abs(activity.change))} less this year, and ten themes we did not touch fell {pct(abs(th4.control_change))}, "
        f"so the fair change below compares against them. "
        f"Net of that, the content on absent approvers met every target. The content on blocked invoices met its "
        f"escalation target but not its bot target, and more content will not close that gap.")]

    story += [Paragraph("Tickets: fair change against the brief targets", memo.HEAD),
              memo.table(["Theme", "Apr\u2013Jun 2025", "Apr\u2013Jun 2026", "Naive change", "Fair change", "Target", "Result"],
                         [["Approval stuck, approver away", int(th4.n_2025), int(th4.n_2026), pct(th4.naive_change, True),
                           pct(th4.fair_change, True), pct(th4.target, True), th4.result],
                          ["Invoice blocked in matching", int(th3.n_2025), int(th3.n_2026), pct(th3.naive_change, True),
                           pct(th3.fair_change, True), pct(th3.target, True), th3.result]],
                         [52, 18, 18, 18.7, 18, 15, 22])]

    b4, b3 = bot.loc["TH04"], bot.loc["TH03"]
    story += [Paragraph("Bot and support handling", memo.HEAD),
              memo.table(["Measure", "Apr\u2013Jun 2025", "Apr\u2013Jun 2026", "Target", "Result"],
                         [["Approvals: bot solves the chat", pct(b4.bot_resolution_2025), pct(b4.bot_resolution_2026), "60%", "met"],
                          ["Approvals: bot could not answer", int(b4.bot_couldnt_answer_2025), int(b4.bot_couldnt_answer_2026), "1 or fewer", "met"],
                          ["Blocked invoices: bot solves the chat", pct(b3.bot_resolution_2025), pct(b3.bot_resolution_2026), "45%", "missed"],
                          ["Blocked invoices: unnecessary escalations", int(b3.unnecessary_escalations_2025),
                           int(b3.unnecessary_escalations_2026), "2 or fewer", "met"]],
                         [70, 22.7, 22, 25, 22]),
              Spacer(1, 3), memo.p(
        f"The bot cites the new invoice article in {pct(reach.loc['C027'].share_citing)} of these chats, but most are "
        f"about block reasons our older article (C003) already covers, and the bot does not find it well. "
        f"This needs a bot fix, not more content.")]

    story += [Paragraph("Two smaller results, read with care", memo.HEAD), memo.p(
        f"<b>Reminders work.</b> Approvers at a random half of clients got weekly reminders to set a substitute "
        f"from 4 May: {pct(a26)} did, against {pct(b26)} elsewhere, {half_up(nudge.adoption * 100)} points more (95% range "
        f"{half_up(nudge.ci_low * 100)} to {half_up(nudge.ci_high * 100)}). Random groups make this our strongest evidence; "
        f"a simple before-and-after would have claimed {half_up(naive_nudge * 100)} points."),
        memo.p(
        f"<b>Training: too early to tell.</b> Wrong answers on blocked invoices fell from "
        f"{pct(naive_w.loc['2025'].wrong_answer_rate)} to {pct(naive_w.loc['2026'].wrong_answer_rate)}. But while half "
        f"the team was trained, trained and untrained agents each gave {int(fair_w.loc['trained'].wrong_answers)} "
        f"wrong answer, in {int(fair_w.loc['trained'].agent_tickets)} and "
        f"{int(fair_w.loc['not yet trained'].agent_tickets)} tickets: far too few to show a difference.")]

    story += [Paragraph("Decisions needed", memo.HEAD), memo.decisions([
        ("Make the substitute reminders standard for all clients before every holiday season. The other half of "
         "clients has been receiving them since 6 July, as the pilot planned.", f"By {DECIDE_BY}"),
        ("Product: add a bot fix to the third-quarter plan, so the bot finds and uses the existing blocked-invoice "
         "article (C003).", "Q3 planning"),
        ("Support: keep the matching training for all new agents, and judge it on their first 50 tickets over the "
         "next two quarters.", "Review January 2027"),
    ])]

    story += [Paragraph("Note on method", memo.NOTE_HEAD), Paragraph(memo.t(
        "Same quarter in both years; the fair change divides each theme's change by that of ten untouched themes. "
        "Labels come from the answer key (a perfect classifier). Agents are reported by training wave, never as "
        "individuals. Definitions: docs/metric_definitions.md."), memo.NOTE)]
    return story


def main():
    OUT.mkdir(exist_ok=True)
    path = OUT / "impact_readout.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm,
                            topMargin=28 * mm, bottomMargin=20 * mm, title="Impact Readout",
                            author=memo.AUTHOR, subject="Spendstone: impact of the new help content, April to June 2026")
    doc.build(readout(), onFirstPage=memo.page, onLaterPages=memo.page)
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
