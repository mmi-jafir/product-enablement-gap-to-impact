# Codebook: the list of ticket themes

The classifier labels every ticket with one theme from `codebook.csv`. The codebook is built in two stages, AI first and a person second:

1. **AI proposes** (`step5_discover_themes.py`): a model reads 200 random ticket summaries and proposes themes, named after what customers experience. Output: `proposed_codebook.csv` and `discovery_report.md`.
2. **A person curates**: reviews the proposal and saves the final version as `codebook.csv`.

## How to curate

Open `proposed_codebook.csv` next to `discovery_report.md` and work through these questions:

| Check | What to do |
|---|---|
| Do two themes describe the same problem? | Merge them. |
| Does one theme mix two different problems? | Split it. |
| Is a theme named after a cause ("users don't understand…")? | Rename it after the symptom ("invoice blocked in matching"). Causes are labelled separately. |
| Could two people disagree on which theme a ticket belongs to? | Sharpen `description`, `includes` and `excludes`. |
| Is a theme tiny (under about 2% of tickets)? | Fold it into the closest theme. |

Keep 10 to 20 themes. Columns of `codebook.csv`: `theme_key` (snake_case), `name`, `description`, `includes`, `excludes`.

The discovery report compares the proposal with the planted themes. That comparison is for evaluating discovery only: the curated codebook must not simply copy the planted list, or the theme-discovery test means nothing.
