"""
config.py: one place for every setting the data generator uses.

Why a separate file? Each generator script (01 to 06) reads its numbers from
here, so a reviewer can see every assumption in one place, and changing a
number never means hunting through code.
"""
from datetime import date
from pathlib import Path

# ---------------------------------------------------------------------------
# Reproducibility
# ---------------------------------------------------------------------------
# A "seed" makes the random choices repeatable: run the script twice and you
# get exactly the same data. Change it and you get a different (but equally
# valid) Spendstone.
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Folders (worked out relative to this file, so the repo can live anywhere)
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
WORLD_DIR = REPO_ROOT / "spendstone_world"
MASTER_DATA_DIR = WORLD_DIR / "master_data"
HELP_CENTER_DIR = WORLD_DIR / "help_center"

# ---------------------------------------------------------------------------
# LLM models (used from step 2 on; step 1 makes no API calls)
# ---------------------------------------------------------------------------
# The API key is read from a local .env file that is never committed.
# Model names are checked against the Anthropic docs before the first call.
GENERATOR_MODEL = "claude-sonnet-5-5"
GENERATOR_MODEL_TRICKY = "claude-opus-5-5"
CLASSIFIER_MODEL = "claude-haiku-5-5"

# ---------------------------------------------------------------------------
# Time period
# ---------------------------------------------------------------------------
DATES_START = date(2025, 1, 1)     # start of the diagnose year
DATES_END = date(2026, 6, 30)      # end of the impact period

RELEASE_E_INVOICE = date(2025, 3, 3)       # Month 3
RELEASE_APPROVAL_EDITOR = date(2025, 6, 2)  # Month 6
RELEASE_SAP_CONNECTOR = date(2025, 9, 1)    # Month 9

# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------
N_CLIENTS = 120
CLIENTS_BY_COUNTRY = {"DE": 80, "AT": 22, "CH": 18}
CLIENTS_BY_ACCOUNTING_SYSTEM = {"DATEV": 60, "SAP": 36, "Dynamics": 24}
N_CLIENTS_LIVE_IN_2025 = 35          # feeds the "first 90 days" finding
SHARE_2025_CLIENTS_BY_JUNIOR = 0.45  # share onboarded by consultants < 12 months
AVERAGE_CONTRACT_EUR = 70_000        # 120 x 70k is about EUR 8.4M revenue
EMPLOYEES_MIN, EMPLOYEES_MAX = 200, 2_000
SHARE_CLIENTS_GERMAN_DEFAULT = 0.35  # clients whose staff mostly work in German

# ---------------------------------------------------------------------------
# Users (people at clients, plus their suppliers using the portal)
# ---------------------------------------------------------------------------
N_USERS = 3_000
MIN_USERS_PER_CLIENT = 10
ROLE_SHARES = {           # share of all users
    "requester": 0.45,
    "approver": 0.15,
    "ap_clerk": 0.08,
    "finance_admin": 0.04,
    "supplier": 0.28,
}
# Chance that a user writes in German, depending on the client's default
SHARE_GERMAN_USERS = {"de_client": 0.55, "en_client": 0.05, "supplier": 0.20}

# ---------------------------------------------------------------------------
# Staff (18 people). Fixed by hand, not random, because the planted findings
# depend on exactly who is new and who speaks German.
# job, team, start_date, speaks_german
# ---------------------------------------------------------------------------
STAFF = [
    # Support agents: Finance & Integrations (invoices, matching, accounting)
    ("ST01", "support_agent", "Finance & Integrations", date(2021, 4, 1), True),
    ("ST02", "support_agent", "Finance & Integrations", date(2022, 9, 1), False),
    ("ST03", "support_agent", "Finance & Integrations", date(2024, 3, 1), True),
    ("ST04", "support_agent", "Finance & Integrations", date(2025, 2, 3), False),
    ("ST05", "support_agent", "Finance & Integrations", date(2025, 6, 2), True),
    ("ST06", "support_agent", "Finance & Integrations", date(2025, 8, 4), False),
    # Support agents: Core (requests, approvals, supplier portal)
    ("ST07", "support_agent", "Core", date(2020, 11, 2), True),
    ("ST08", "support_agent", "Core", date(2023, 1, 9), False),
    ("ST09", "support_agent", "Core", date(2024, 5, 6), False),
    ("ST10", "support_agent", "Core", date(2024, 7, 1), True),
    ("ST11", "support_agent", "Core", date(2024, 9, 2), False),
    ("ST12", "support_agent", "Core", date(2025, 4, 1), False),
    # Implementation consultants (set up new clients)
    ("ST13", "implementation_consultant", "Implementation", date(2019, 10, 1), True),
    ("ST14", "implementation_consultant", "Implementation", date(2020, 6, 1), False),
    ("ST15", "implementation_consultant", "Implementation", date(2021, 3, 1), True),
    ("ST16", "implementation_consultant", "Implementation", date(2022, 5, 2), True),
    ("ST17", "implementation_consultant", "Implementation", date(2024, 10, 1), True),
    ("ST18", "implementation_consultant", "Implementation", date(2025, 1, 13), False),
]

# ===========================================================================
# STEP 3: ticket skeletons (numbers from spendstone_world/ticket_spec.md)
# ===========================================================================
TICKET_YEAR_END = date(2025, 12, 31)

# Tickets per theme and cause: (code, coach_team, coach_users, other, unclear)
CAUSES = ["code", "coach_team", "coach_users", "other", "unclear"]
THEME_CAUSE_COUNTS = {
    "TH01": (80, 4, 20, 12, 4),   "TH02": (55, 0, 8, 4, 3),
    "TH03": (10, 24, 83, 8, 5),   "TH04": (6, 4, 64, 4, 2),
    "TH05": (14, 0, 70, 2, 4),    "TH06": (4, 30, 7, 2, 2),
    "TH07": (14, 30, 0, 8, 3),    "TH08": (32, 18, 0, 6, 4),
    "TH09": (8, 4, 52, 8, 3),     "TH10": (3, 4, 23, 4, 1),
    "TH11": (8, 4, 32, 4, 2),     "TH12": (0, 0, 2, 58, 0),
    "TH13": (28, 0, 8, 2, 2),     "TH14": (6, 28, 9, 4, 3),
    "TH15": (2, 0, 22, 14, 2),
}

# Who raises tickets on each theme (roles from users.csv)
THEME_ROLES = {
    "TH01": ["ap_clerk", "supplier"], "TH02": ["ap_clerk"], "TH03": ["ap_clerk"],
    "TH04": ["requester"], "TH05": ["finance_admin"],
    "TH06": ["requester", "finance_admin"], "TH07": ["finance_admin"],
    "TH08": ["finance_admin"], "TH09": ["supplier"], "TH10": ["supplier", "ap_clerk"],
    "TH11": ["requester"], "TH12": ["finance_admin"], "TH13": ["ap_clerk"],
    "TH14": ["approver", "finance_admin"], "TH15": ["supplier"],
}
# Themes that only come from clients with a certain accounting system
THEME_ACCOUNTING_SYSTEM = {"TH07": "DATEV", "TH08": "SAP"}
# Which support team handles each theme
CORE_THEMES = {"TH04", "TH05", "TH06", "TH09", "TH10", "TH11", "TH12", "TH14", "TH15"}

# Timing: extra weight on certain days or months (1 = normal)
MONTH_WEIGHTS = {
    "TH01": {3: 3.0, 4: 2.5, 5: 2.0, 6: 1.5},    # spike after the March launch
    "TH05": {6: 2.5, 7: 2.0, 8: 1.5},            # spike after the June redesign
    "TH08": {9: 2.0, 10: 1.6, 11: 1.2},          # spike after the September release
    "TH12": {1: 4.0},                            # renewals in January
}
HOLIDAY_SEASON_WEIGHT = {"TH04": 3.0}            # approvers away
MONTH_END_WEIGHT = {"TH07": 4.0}                 # DATEV exports at month-end
WEEKEND_WEIGHT = 0.1

# Language: 200 German tickets; fixed shares for two themes, the rest spread evenly
N_GERMAN = 200
THEME_GERMAN_SHARE = {"TH07": 0.50, "TH01": 0.35}

# Handled by: totals, and fixed splits for three themes (bot_only, bot_then_agent, agent_only)
HANDLED_BY_TOTALS = {"bot_only": 350, "bot_then_agent": 450, "agent_only": 200}
# Theme 3: blocked invoices mostly need a person (room for findings 6 and 7)
HANDLED_BY_OVERRIDES = {"TH04": (4, 68, 8), "TH15": (2, 34, 4), "TH12": (3, 27, 30),
                        "TH03": (26, 69, 35)}
# For all other themes: how likely each cause is to be solved by the bot alone,
# or to arrive by email (code and setup problems rarely end with the bot)
BOT_ONLY_WEIGHT = {"unclear": 4, "coach_users": 3, "other": 2, "code": 0.6, "coach_team": 0.5}
AGENT_ONLY_WEIGHT = {"code": 1.5, "coach_team": 1.5, "other": 1.5, "coach_users": 0.8, "unclear": 0.5}

# Handling quality: totals (ticket_spec.md)
HANDLING_TOTALS = {
    "handled_well": 650, "bot_couldnt_answer": 100, "wrong_answer_agent": 80,
    "wrong_answer_bot": 60, "too_many_back_and_forths": 60, "unnecessary_escalation": 50,
}
BOT_COULDNT_ANSWER_IN_GAP_THEMES = 62     # finding 2: most cases in themes 4 and 15
GAP_THEMES = ["TH04", "TH15"]
UNNECESSARY_ESCALATIONS_IN_TH03 = 30      # finding 7: about 60% in theme 3
NEW_AGENT_WRONG_ANSWER_MULTIPLIER = 3     # finding 6
NEW_AGENT_WRONG_ANSWER_TH03_SHARE = 0.6   # finding 6: mostly on theme 3
NEW_AGENT_MAX_DAYS = 91                   # "new" = first 3 months
NEW_AGENT_TH03_ROUTING_WEIGHT = 2.0       # newcomers get theme 3 twice as often

# Finding 5: Coach team tickets cluster in clients' first 90 days
COACH_TEAM_EARLY_SHARE = 0.70
EARLY_FROM_JUNIOR_CLIENT_SHARE = 0.75

# Visible tags: wrong and missing counts, overall and for themes 3 and 13 (finding 8)
TAGS_WRONG_TOTAL, TAGS_MISSING_TOTAL = 150, 150
TAGS_BAD_BY_THEME = {"TH03": (33, 32), "TH13": (10, 10)}   # (wrong, missing)

N_TRICKY = 100            # deliberately tricky tickets (on top of the 40 Unclear)
N_FAKE_PII = 150          # tickets that get a made-up name, email, phone or IBAN

# ===========================================================================
# STEP 4: writing the conversations (Anthropic API)
# ===========================================================================
# Prices in USD per million tokens, checked in the Anthropic docs on
# 9 Dec 2026 (Claude Sonnet 5.5). The Batch API halves both.
PRICE_INPUT_PER_M = 2.00
PRICE_OUTPUT_PER_M = 10.00
BATCH_DISCOUNT = 0.5
MAX_OUTPUT_TOKENS = 3_000
N_TEST_TICKETS = 10
BATCH_POLL_SECONDS = 60
