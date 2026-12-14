"""
Evaluation: how far can we trust the labels?

Three sources of labels are compared:
  answer key   the true labels, known because the data is synthetic
  AI labels    from step 6 (one set per prompt version)
  hand labels  a person's labels for 150 random tickets, made before seeing the AI's

Plus one check that needs no AI at all: how reliable are the tags support
agents put on tickets? (If tags were reliable, nobody would need a classifier.)

Theme labels need one extra step. The AI uses the curated codebook's keys
(e.g. "invoice_blocked_in_matching"), the answer key uses the planted IDs
(TH01-TH15). Each codebook key is matched to the planted theme most of its
tickets belong to; "purity" says how clean that match is.
"""
import pandas as pd

LABELS = ["theme", "cause", "handling"]


# ---------------------------------------------------------------------------
# Tags (no AI involved)
# ---------------------------------------------------------------------------
def tag_reliability(tickets, answer_key, tag_vocabulary):
    """Is the first visible tag the right one for the ticket's true theme?"""
    correct_tag = tag_vocabulary.dropna(subset=["correct_for_theme"]).set_index("correct_for_theme").tag
    d = tickets[["ticket_id", "tags"]].merge(answer_key[["ticket_id", "theme_id"]], on="ticket_id")
    first = d.tags.fillna("").str.split(",").str[0].str.strip()
    d["tag_status"] = "wrong"
    d.loc[first == "", "tag_status"] = "missing"
    d.loc[first == d.theme_id.map(correct_tag), "tag_status"] = "correct"
    return d


# ---------------------------------------------------------------------------
# Themes: match codebook keys to planted themes
# ---------------------------------------------------------------------------
def theme_mapping(pred, truth):
    """For each predicted theme key: the planted theme most of its tickets belong to."""
    d = pred[["ticket_id", "theme_key"]].merge(truth[["ticket_id", "theme"]], on="ticket_id")
    rows = []
    for key, g in d.groupby("theme_key"):
        counts = g.theme.value_counts()
        rows.append({"theme_key": key, "planted_theme": counts.index[0],
                     "tickets": len(g), "purity": counts.iloc[0] / len(g)})
    return pd.DataFrame(rows).sort_values("tickets", ascending=False)


def with_mapped_theme(pred, mapping):
    out = pred.copy()
    out["theme"] = out.theme_key.map(mapping.set_index("theme_key").planted_theme)
    return out


# ---------------------------------------------------------------------------
# Accuracy
# ---------------------------------------------------------------------------
def compare(pred, truth, by=None):
    """Share of tickets where pred and truth agree, for each label (optionally per group)."""
    d = pred.merge(truth, on="ticket_id", suffixes=("_pred", "_true"))
    groups = [("all", d)] if by is None else list(d.groupby(by))
    rows = []
    for name, g in groups:
        row = {"group": name, "tickets": len(g)}
        for label in LABELS:
            if f"{label}_pred" in g and f"{label}_true" in g:
                row[label] = (g[f"{label}_pred"] == g[f"{label}_true"]).mean()
        rows.append(row)
    return pd.DataFrame(rows)


def confusion(pred, truth, label):
    """Rows: true label. Columns: predicted label. Cells: number of tickets."""
    d = pred.merge(truth, on="ticket_id", suffixes=("_pred", "_true"))
    return pd.crosstab(d[f"{label}_true"], d[f"{label}_pred"], margins=True)


def truth_table(answer_key):
    """The answer key with column names matching the AI labels."""
    t = answer_key.rename(columns={"theme_id": "theme"})[["ticket_id", "theme", "cause", "handling", "best_guess_if_unclear"]]
    return t


def quality_signals(pred):
    """Signals that need no answer key: Unclear share, low confidence, made-up quotes."""
    return pd.Series({
        "tickets": len(pred),
        "unclear share (target under 5%)": (pred.cause == "unclear").mean(),
        "low confidence (to human review)": (pred.confidence == "low").mean(),
        "evidence quote found in ticket": pred.evidence_found_in_ticket.mean(),
    })
