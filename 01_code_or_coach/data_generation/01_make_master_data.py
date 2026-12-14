"""
Step 1 of the Spendstone data generator: master data.

What it builds (all CSV files in spendstone_world/master_data/):
    staff.csv    18 support agents and implementation consultants
    clients.csv  120 client companies
    users.csv    3,000 people at clients and their suppliers
    themes.csv   the 15 planted ticket themes (ANSWER SIDE: never shown to the AI)
    content.csv  25 help articles (titles and metadata; the text comes in step 2)
    dates.csv    one row per day, 1 Jan 2025 to 30 Jun 2026, for Power BI

Why plain code and no AI here? Every number in these tables must match the
spec exactly, and the planted findings depend on them (for example, which
clients went live in 2025 and who onboarded them). Code guarantees that;
an LLM would only approximate it.

How to run (from the repo root):
    python 01_code_or_coach/data_generation/01_make_master_data.py
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd

import config as cfg

rng = np.random.default_rng(cfg.RANDOM_SEED)


# ===========================================================================
# Small helpers
# ===========================================================================
def next_weekday(d: date) -> date:
    """Move a date forward to Monday if it falls on a weekend
    (companies don't go live on Saturdays)."""
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def months_of_experience(start: date, on: date) -> float:
    """How long someone had worked at Spendstone on a given day, in months."""
    return (on - start).days / 30.44


# ===========================================================================
# 1. Staff: copied from config, where it is set by hand on purpose
# ===========================================================================
def make_staff() -> pd.DataFrame:
    staff = pd.DataFrame(
        cfg.STAFF,
        columns=["staff_id", "job", "team", "start_date", "speaks_german"],
    )
    # Experience level is NOT stored: it is worked out at each ticket's date
    # (data model rule "tenure is calculated, not stored").
    return staff


# ===========================================================================
# 2. Clients
# ===========================================================================
NAME_START = ["Brav", "Kell", "Lun", "Mav", "Ost", "Pel", "Quen", "Rav", "Sol",
              "Tarn", "Vel", "Wim", "Zan", "Hal", "Fenn", "Dar", "Gor", "Ilm",
              "Jor", "Nev", "Ard", "Bel", "Cor", "Eld"]
NAME_END = ["ix", "oria", "ent", "ova", "ella", "on", "ara", "is", "or", "ett",
            "ium", "ano"]
INDUSTRIES = {  # English label for the table, German word for the name
    "Mechanical engineering": "Maschinenbau",
    "Logistics": "Logistik",
    "Medical technology": "Medizintechnik",
    "Food production": "Lebensmittel",
    "Plastics": "Kunststofftechnik",
    "Electrical engineering": "Elektrotechnik",
    "Building materials": "Baustoffe",
    "Automotive supply": "Fahrzeugteile",
    "Wholesale": "Handel",
    "Packaging": "Verpackung",
}
# Roots that look like real companies or plain words, so they are skipped
BLOCKED_ROOTS = {"Solara", "Corium", "Corix", "Ardor", "Joris", "Velor", "Corona"}
LEGAL_FORMS = {
    "DE": (["GmbH", "AG", "GmbH & Co. KG"], [0.65, 0.15, 0.20]),
    "AT": (["GmbH", "AG"], [0.8, 0.2]),
    "CH": (["AG", "GmbH"], [0.7, 0.3]),
}


def invented_company_names(countries, industries) -> list:
    """Invented names like 'Ravoria Logistik GmbH'. Roots are random syllables
    so they are unlikely to match a real firm (the README says any
    resemblance is unintended)."""
    names, used_roots = [], set()
    for country, industry in zip(countries, industries):
        while True:
            root = rng.choice(NAME_START) + rng.choice(NAME_END)
            if root not in used_roots and root not in BLOCKED_ROOTS:
                used_roots.add(root)
                break
        forms, weights = LEGAL_FORMS[country]
        names.append(f"{root} {INDUSTRIES[industry]} {rng.choice(forms, p=weights)}")
    return names


def spread_out_list(counts: dict) -> np.ndarray:
    """Turn {'DE': 80, 'AT': 22, ...} into a shuffled list with exactly
    those counts. Used wherever the spec fixes exact numbers."""
    values = np.concatenate([[k] * v for k, v in counts.items()])
    rng.shuffle(values)
    return values


def make_go_live_dates() -> list:
    """35 clients go live during 2025 (spread Feb to Dec); the other 85 went
    live between 2020 and 2024, more of them recently (a growing company)."""
    n_2025 = cfg.N_CLIENTS_LIVE_IN_2025
    n_older = cfg.N_CLIENTS - n_2025

    # 2025 cohort: evenly spaced with a little random jitter
    first, last = date(2025, 2, 3), date(2025, 12, 1)
    span = (last - first).days
    offsets = np.linspace(0, span, n_2025) + rng.integers(-5, 6, n_2025)
    cohort_2025 = [next_weekday(first + timedelta(days=int(max(0, min(span, o)))))
                   for o in offsets]

    # Older clients: square root of a random number puts more dates near the
    # end of the range, so the client base grows over time
    old_first, old_last = date(2020, 3, 2), date(2024, 12, 2)
    old_span = (old_last - old_first).days
    older = [next_weekday(old_first + timedelta(days=int(old_span * np.sqrt(u))))
             for u in rng.random(n_older)]
    return older + cohort_2025


def pick_consultant(contract_start: date, staff: pd.DataFrame, want_junior: bool):
    """Choose who onboarded a client. Only consultants who had already
    joined can be chosen. 'Junior' means under 12 months at Spendstone on
    the day the onboarding started (planted finding 5)."""
    consultants = staff[staff.job == "implementation_consultant"]
    already_joined = consultants[consultants.start_date <= contract_start]
    experience = already_joined.start_date.apply(
        lambda s: months_of_experience(s, contract_start))
    juniors = already_joined[experience < 12]
    seniors = already_joined[experience >= 12]
    pool = juniors if (want_junior and len(juniors)) else seniors
    if pool.empty:  # very early clients: take whoever was there
        pool = already_joined
    return rng.choice(pool.staff_id.values)


def make_clients(staff: pd.DataFrame) -> pd.DataFrame:
    n = cfg.N_CLIENTS
    countries = spread_out_list(cfg.CLIENTS_BY_COUNTRY)
    systems = spread_out_list(cfg.CLIENTS_BY_ACCOUNTING_SYSTEM)
    industries = rng.choice(list(INDUSTRIES), size=n)

    # Company size: most clients are smaller, a few large (a "long tail")
    employees = rng.lognormal(mean=np.log(650), sigma=0.55, size=n)
    employees = (np.clip(employees, cfg.EMPLOYEES_MIN, cfg.EMPLOYEES_MAX)
                 .round(-1).astype(int))

    # Contract value grows with company size, with some noise, then is
    # scaled so the average is exactly the EUR 70k from the company profile
    raw = (25_000 + 50 * employees) * rng.uniform(0.85, 1.15, n)
    contract_value = (raw * cfg.AVERAGE_CONTRACT_EUR / raw.mean()).round(-2).astype(int)

    go_live = make_go_live_dates()
    # Onboarding takes 8 to 12 weeks, so the contract starts before go-live
    contract_start = [g - timedelta(days=int(rng.integers(56, 85))) for g in go_live]

    # Who onboarded each client. For the 2025 cohort, a fixed share goes to
    # junior consultants (where one had already joined).
    is_2025 = np.array([g.year == 2025 for g in go_live])
    idx_2025 = np.where(is_2025)[0]
    n_junior = round(cfg.SHARE_2025_CLIENTS_BY_JUNIOR * len(idx_2025))
    junior_rows = set(rng.choice(idx_2025, size=n_junior, replace=False))
    onboarded_by = [pick_consultant(cs, staff, want_junior=(i in junior_rows))
                    for i, cs in enumerate(contract_start)]

    default_language = np.where(
        rng.random(n) < cfg.SHARE_CLIENTS_GERMAN_DEFAULT, "de", "en")

    clients = pd.DataFrame({
        "client_name": invented_company_names(countries, industries),
        "industry": industries,
        "country": countries,
        "employees": employees,
        "default_language": default_language,
        "accounting_system": systems,
        "contract_value_eur": contract_value,
        "contract_start": contract_start,
        "go_live_date": go_live,
        "onboarded_by": onboarded_by,
    })
    # Number clients in go-live order, so CL001 is the oldest client
    clients = clients.sort_values("go_live_date").reset_index(drop=True)
    clients.insert(0, "client_id", [f"CL{i:03d}" for i in range(1, n + 1)])
    return clients


# ===========================================================================
# 3. Users
# ===========================================================================
def users_per_client(employees: pd.Series) -> np.ndarray:
    """Split 3,000 users across clients in proportion to company size,
    with at least 10 per client, adding up to exactly 3,000."""
    n_clients = len(employees)
    base = np.full(n_clients, cfg.MIN_USERS_PER_CLIENT)
    remaining = cfg.N_USERS - base.sum()
    share = employees.values / employees.sum() * remaining
    extra = np.floor(share).astype(int)
    # Hand out the leftover users to the clients with the biggest remainders
    leftover = remaining - extra.sum()
    extra[np.argsort(share - extra)[::-1][:leftover]] += 1
    return base + extra


def make_users(clients: pd.DataFrame) -> pd.DataFrame:
    roles = list(cfg.ROLE_SHARES)
    role_p = np.array(list(cfg.ROLE_SHARES.values()))
    # Every client needs these people for its tickets to make sense
    must_have = ["finance_admin", "ap_clerk", "approver", "approver",
                 "supplier", "supplier"]
    last_possible_day = date(2025, 12, 15)

    rows = []
    for client, n in zip(clients.itertuples(), users_per_client(clients.employees)):
        client_roles = must_have + list(rng.choice(roles, size=n - len(must_have), p=role_p))
        for role in client_roles:
            is_supplier = role == "supplier"
            if is_supplier:
                p_german = cfg.SHARE_GERMAN_USERS["supplier"]
            elif client.default_language == "de":
                p_german = cfg.SHARE_GERMAN_USERS["de_client"]
            else:
                p_german = cfg.SHARE_GERMAN_USERS["en_client"]
            # Accounts are created after go-live; suppliers are invited later
            mean_delay = 90 if is_supplier else 45
            created = client.go_live_date + timedelta(days=int(rng.exponential(mean_delay)))
            created = max(client.go_live_date, min(created, last_possible_day))
            rows.append({
                "client_id": client.client_id,
                "user_type": "supplier" if is_supplier else "client_staff",
                "role": role,
                "language": "de" if rng.random() < p_german else "en",
                "created_at": created,
            })
    users = pd.DataFrame(rows)
    users.insert(0, "user_id", [f"U{i:05d}" for i in range(1, len(users) + 1)])
    return users


# ===========================================================================
# 4. Themes: the 15 planted themes (from theme_list.md and ticket_spec.md)
# ANSWER SIDE: this file must never be passed to the classifier or to theme
# discovery, or the test "does the AI find the themes itself?" is spoiled.
# ===========================================================================
THEMES = [
    # id, name, module, who asks, main cause, sometimes also, timing, tickets
    ("TH01", "E-invoice (XRechnung/ZUGFeRD) is rejected", "Invoice Capture",
     "AP clerk, supplier", "code", "coach_users",
     "Only from March launch, spike in first months", 120),
    ("TH02", "Invoice data read wrongly (amount, VAT, date)", "Invoice Capture",
     "AP clerk", "code", "", "Even", 70),
    ("TH03", "Invoice blocked in matching", "Invoice Matching",
     "AP clerk", "coach_users", "coach_team", "Even", 130),
    ("TH04", "Approval stuck, approver is away", "Approval Workflows",
     "Requester", "coach_users", "", "Peaks in summer and December holidays", 80),
    ("TH05", "New approval rules editor is confusing", "Approval Workflows",
     "Finance admin", "coach_users", "code", "Only from June redesign", 90),
    ("TH06", "Request goes to the wrong approver", "Approval Workflows",
     "Requester, finance admin", "coach_team", "coach_users", "Even", 45),
    ("TH07", "Booking export to DATEV is rejected", "Accounting Integrations",
     "Finance admin", "coach_team", "code", "Peaks at month-end", 55),
    ("TH08", "SAP connector sync errors", "Accounting Integrations",
     "Finance admin", "code", "coach_team", "Only from September release", 60),
    ("TH09", "Supplier can't log in to the portal", "Supplier Portal",
     "Supplier", "coach_users", "", "Even", 75),
    ("TH10", "Supplier's bank details change is on hold", "Supplier Portal",
     "Supplier, AP clerk", "coach_users", "", "Even", 35),
    ("TH11", "How to create a request for something not in the catalogue",
     "Purchase Requests", "Requester", "coach_users", "", "Even", 50),
    ("TH12", "Licence, user seat or billing questions", "",
     "Finance admin", "other", "", "Peaks in January (renewals)", 60),
    ("TH13", "Duplicate invoice not detected, or wrongly flagged",
     "Invoice Capture", "AP clerk", "code", "coach_users", "Even", 40),
    ("TH14", "User can't see or approve invoices they should have access to",
     "Approval Workflows", "Approver, finance admin", "coach_team", "coach_users",
     "Even", 50),
    ("TH15", "Supplier asks when they will be paid", "Supplier Portal",
     "Supplier", "coach_users", "other", "Even", 40),
]
THEME_ACTIVE_FROM = {"TH01": cfg.RELEASE_E_INVOICE,
                     "TH05": cfg.RELEASE_APPROVAL_EDITOR,
                     "TH08": cfg.RELEASE_SAP_CONNECTOR}


# ===========================================================================
# 5. Content: 25 help articles (12 linked to a theme, 13 general)
# The article TEXT is written by the LLM in step 2; here we fix what exists,
# when it was published, and what it must or must not cover (scope_note).
# Themes 4, 12 and 15 deliberately have no article (planted finding 2).
# ===========================================================================
ARTICLES = [
    # id, theme, module, title_en, title_de, published, scope_note
    ("C001", "TH01", "Invoice Capture",
     "Sending and receiving e-invoices (XRechnung, ZUGFeRD)",
     "E-Rechnungen senden und empfangen (XRechnung, ZUGFeRD)",
     cfg.RELEASE_E_INVOICE, "Published with the launch."),
    ("C002", "TH02", "Invoice Capture",
     "Checking and correcting invoice data read by Spendstone",
     "Von Spendstone ausgelesene Rechnungsdaten prüfen und korrigieren",
     date(2023, 5, 15), ""),
    ("C003", "TH03", "Invoice Matching",
     "Why an invoice is blocked in matching: tolerance rules explained",
     "Warum eine Rechnung im Abgleich blockiert ist: Toleranzregeln erklärt",
     date(2023, 2, 6), "Clear and correct; struggles here come from users and new support agents."),
    ("C004", "TH05", "Approval Workflows",
     "Using the approval rules editor",
     "Den Editor für Freigaberegeln verwenden",
     cfg.RELEASE_APPROVAL_EDITOR,
     "Good, complete article; users still struggle (planted finding 1: Coach now, Code later)."),
    ("C005", "TH06", "Approval Workflows",
     "How requests are routed to approvers (cost centres)",
     "Wie Anforderungen an Freigebende weitergeleitet werden (Kostenstellen)",
     date(2023, 9, 4), ""),
    ("C006", "TH07", "Accounting Integrations",
     "DATEV export: account mapping and common errors",
     "DATEV-Export: Kontenzuordnung und häufige Fehler",
     date(2022, 11, 7), ""),
    ("C007", "TH08", "Accounting Integrations",
     "Connecting SAP with the new Spendstone SAP connector",
     "SAP mit dem neuen Spendstone-SAP-Connector verbinden",
     cfg.RELEASE_SAP_CONNECTOR, "Published with the release."),
    ("C008", "TH09", "Supplier Portal",
     "Supplier portal login and resending invitation links",
     "Anmeldung im Lieferantenportal und Einladungslinks erneut senden",
     date(2023, 3, 13), ""),
    ("C009", "TH10", "Supplier Portal",
     "Why bank detail changes need a second check",
     "Warum Änderungen der Bankverbindung eine zweite Prüfung brauchen",
     date(2024, 1, 22), ""),
    ("C010", "TH11", "Purchase Requests",
     "Requesting items that are not in the catalogue",
     "Artikel anfordern, die nicht im Katalog sind",
     date(2022, 8, 1), ""),
    ("C011", "TH13", "Invoice Capture",
     "How duplicate invoice detection works",
     "So funktioniert die Erkennung doppelter Rechnungen",
     date(2023, 10, 9), ""),
    ("C012", "TH14", "Approval Workflows",
     "Roles and permissions: who can see and approve invoices",
     "Rollen und Berechtigungen: Wer Rechnungen sehen und freigeben darf",
     date(2023, 6, 12), ""),
    # ----- general articles (no theme) -----
    ("C013", None, "General", "Getting started with Spendstone",
     "Erste Schritte mit Spendstone", date(2021, 1, 11), ""),
    ("C014", None, "Purchase Requests",
     "Creating a purchase request from the catalogue",
     "Eine Bestellanforderung aus dem Katalog erstellen", date(2021, 1, 11), ""),
    ("C015", None, "Approval Workflows", "How approvals work: an overview",
     "So funktionieren Freigaben: ein Überblick", date(2021, 2, 1),
     "Must NOT mention substitutes or out-of-office delegation (theme 4 gap)."),
    ("C016", None, "Approval Workflows", "Approving on your phone",
     "Freigaben auf dem Smartphone", date(2022, 4, 4),
     "Must NOT mention substitutes or out-of-office delegation (theme 4 gap)."),
    ("C017", None, "Invoice Capture", "Uploading invoices: PDF and email inbox",
     "Rechnungen hochladen: PDF und E-Mail-Postfach", date(2021, 2, 1), ""),
    ("C018", None, "Invoice Capture", "Reviewing and releasing invoices",
     "Rechnungen prüfen und freigeben", date(2021, 3, 1), ""),
    ("C019", None, "Invoice Capture", "Invoice statuses explained",
     "Rechnungsstatus erklärt", date(2022, 2, 7),
     "Internal invoice statuses only; must NOT explain where suppliers see payment status (theme 15 gap)."),
    ("C020", None, "Supplier Portal", "Supplier portal: an overview for suppliers",
     "Lieferantenportal: ein Überblick für Lieferanten", date(2021, 6, 7),
     "Must NOT explain where suppliers see payment status (theme 15 gap)."),
    ("C021", None, "General", "Adding and removing users",
     "Benutzer hinzufügen und entfernen", date(2021, 4, 12), ""),
    ("C022", None, "Approval Workflows", "Setting up cost centres and budgets",
     "Kostenstellen und Budgets einrichten", date(2022, 3, 14), ""),
    ("C023", None, "Accounting Integrations", "Connecting Microsoft Dynamics",
     "Microsoft Dynamics verbinden", date(2023, 4, 3), ""),
    ("C024", None, "General", "Notification and email settings",
     "Benachrichtigungs- und E-Mail-Einstellungen", date(2021, 9, 6), ""),
    ("C025", None, "General", "Spend reports and exports",
     "Ausgabenberichte und Exporte", date(2022, 6, 13), ""),
]


def make_content() -> pd.DataFrame:
    content = pd.DataFrame(ARTICLES, columns=[
        "content_id", "theme_id", "module", "title_en", "title_de",
        "published_date", "scope_note"])
    content.insert(1, "content_type", "article")
    content["status"] = "live"
    content["path_en"] = "spendstone_world/help_center/en/" + content.content_id + ".md"
    content["path_de"] = "spendstone_world/help_center/de/" + content.content_id + ".md"
    return content[["content_id", "content_type", "title_en", "title_de", "module",
                    "theme_id", "published_date", "status", "scope_note",
                    "path_en", "path_de"]]


def make_themes(content: pd.DataFrame) -> pd.DataFrame:
    themes = pd.DataFrame(THEMES, columns=[
        "theme_id", "theme_name", "module", "who_asks", "main_cause",
        "sometimes_also", "timing", "tickets_2025"])
    themes["active_from"] = themes.theme_id.map(THEME_ACTIVE_FROM).fillna(cfg.DATES_START)
    article_by_theme = content.dropna(subset=["theme_id"]).set_index("theme_id").content_id
    themes["content_id"] = themes.theme_id.map(article_by_theme)  # empty = no article
    return themes[["theme_id", "theme_name", "module", "who_asks", "main_cause",
                   "sometimes_also", "timing", "active_from", "tickets_2025",
                   "content_id"]]


# ===========================================================================
# 6. Dates: one row per day, for Power BI time charts and ticket timing
# ===========================================================================
# German nationwide public holidays (regional ones left out for simplicity)
DE_PUBLIC_HOLIDAYS = {date(2025, 1, 1), date(2025, 4, 18), date(2025, 4, 21),
                      date(2025, 5, 1), date(2025, 5, 29), date(2025, 6, 9),
                      date(2025, 10, 3), date(2025, 12, 25), date(2025, 12, 26),
                      date(2026, 1, 1), date(2026, 4, 3), date(2026, 4, 6),
                      date(2026, 5, 1), date(2026, 5, 14), date(2026, 5, 25)}


def make_dates() -> pd.DataFrame:
    days = pd.date_range(cfg.DATES_START, cfg.DATES_END, freq="D")
    dates = pd.DataFrame({"date": days.date})
    dates["year"] = days.year
    dates["quarter"] = "Q" + days.quarter.astype(str)
    dates["month"] = days.month
    dates["month_name"] = days.strftime("%b")
    dates["iso_week"] = days.isocalendar().week.values
    dates["weekday"] = days.strftime("%a")
    dates["is_weekend"] = days.weekday >= 5
    dates["is_de_public_holiday"] = dates.date.isin(DE_PUBLIC_HOLIDAYS)

    # Month-end window = the last 3 working days of each month (DATEV peaks)
    working = ~dates.is_weekend & ~dates.is_de_public_holiday
    month_key = days.to_period("M")
    rank_from_end = (working[::-1].astype(int)
                     .groupby(month_key[::-1]).cumsum()[::-1])
    dates["is_month_end_window"] = working & (rank_from_end <= 3)

    # Holiday season = summer (July-August) and Christmas (20 Dec - 6 Jan),
    # when approvers are away (theme 4 peaks)
    md = days.month * 100 + days.day
    dates["is_holiday_season"] = (days.month.isin([7, 8]) | (md >= 1220) | (md <= 106))

    # Project period, matching the plan's timeline
    dates["period"] = np.select(
        [days.year == 2025, days.month <= 3],
        ["diagnose", "fixes_built"], default="impact")
    return dates


# ===========================================================================
# 7. Checks: stop with an error if anything doesn't match the spec
# ===========================================================================
def check(staff, clients, users, themes, content, dates):
    agents = staff[staff.job == "support_agent"]
    assert len(staff) == 18 and len(agents) == 12
    assert agents.speaks_german.sum() == 5
    assert (agents.start_date.apply(lambda d: d.year) == 2025).sum() == 4

    assert len(clients) == cfg.N_CLIENTS and clients.client_name.is_unique
    assert clients.country.value_counts().to_dict() == cfg.CLIENTS_BY_COUNTRY
    assert clients.accounting_system.value_counts().to_dict() == cfg.CLIENTS_BY_ACCOUNTING_SYSTEM
    live_2025 = clients[clients.go_live_date.apply(lambda d: d.year) == 2025]
    assert len(live_2025) == cfg.N_CLIENTS_LIVE_IN_2025
    assert abs(clients.contract_value_eur.mean() - cfg.AVERAGE_CONTRACT_EUR) < 500
    # Nobody onboarded a client before they joined Spendstone
    start = staff.set_index("staff_id").start_date
    assert all(clients.contract_start >= clients.onboarded_by.map(start))

    assert len(users) == cfg.N_USERS
    for role in ["finance_admin", "ap_clerk", "approver", "supplier"]:
        assert users[users.role == role].client_id.nunique() == cfg.N_CLIENTS, role
    go_live = clients.set_index("client_id").go_live_date
    assert all(users.created_at >= users.client_id.map(go_live))

    assert len(themes) == 15 and themes.tickets_2025.sum() == 1_000
    assert set(themes[themes.content_id.isna()].theme_id) == {"TH04", "TH12", "TH15"}
    assert len(content) == 25 and content.theme_id.notna().sum() == 12
    assert len(dates) == (cfg.DATES_END - cfg.DATES_START).days + 1

    # A short summary a reviewer can compare with the spec
    junior = live_2025.apply(
        lambda c: months_of_experience(start[c.onboarded_by], c.contract_start) < 12, axis=1)
    print("All checks passed.\n")
    print(f"Clients: {len(clients)} | live in 2025: {len(live_2025)} "
          f"(onboarded by consultants under 12 months: {junior.sum()})")
    print(f"Average contract: EUR {clients.contract_value_eur.mean():,.0f} | "
          f"total revenue: EUR {clients.contract_value_eur.sum() / 1e6:.2f}M")
    print(f"Users: {len(users)} | German-speaking: {(users.language == 'de').mean():.0%}")
    print("Users by role:", {str(k): int(v) for k, v in users.role.value_counts().items()})
    print(f"Dates: {len(dates)} days, {dates.is_month_end_window.sum()} month-end days, "
          f"{dates.is_holiday_season.sum()} holiday-season days")


# ===========================================================================
# Run everything and save
# ===========================================================================
def main():
    staff = make_staff()
    clients = make_clients(staff)
    users = make_users(clients)
    content = make_content()
    themes = make_themes(content)
    dates = make_dates()

    check(staff, clients, users, themes, content, dates)

    cfg.MASTER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    tables = {"staff": staff, "clients": clients, "users": users,
              "themes": themes, "content": content, "dates": dates}
    for name, table in tables.items():
        # Dates are written as YYYY-MM-DD (data model rule)
        table.to_csv(cfg.MASTER_DATA_DIR / f"{name}.csv", index=False,
                     date_format="%Y-%m-%d")
    print(f"\nSaved {len(tables)} tables to {cfg.MASTER_DATA_DIR}")


if __name__ == "__main__":
    main()
