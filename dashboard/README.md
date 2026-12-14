# Power BI report: Diagnose and Impact

One report with two pages. **Diagnose** (Module 1) answers why customers needed help in 2025, and whether Product or Enablement could have prevented it. **Impact** (Module 3) answers whether the new help content worked, compared fairly with themes nobody touched.

> **[Open the live HTML preview of the Power BI report](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)**
> Clickable, with slicers, cross-filtering and tooltips. Switch pages with the tabs at the bottom. Best on a laptop screen.

[![HTML preview of the Power BI report: Diagnose page](screenshots/html_preview_diagnose.png)](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)

[![HTML preview of the Power BI report: Impact page](screenshots/html_preview_impact.png)](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)

*Both images are screenshots of the **HTML preview of the Power BI report**, not of the real `.pbix`. Screenshots of the real `.pbix` are added in `screenshots/` once it is built in Power BI Desktop.*

## What is in this folder

| File | What it is |
|---|---|
| [`data/`](data/) | `fact_tickets` (2025 for Diagnose, April to June 2026 for Impact) plus `fact_adoption` (the reminder pilot) and six small tables: themes (with the Impact groups and targets), causes, handling labels, clients, dates, cost assumptions |
| [`dax_measures.md`](dax_measures.md) | Every measure, with a one-line explanation and the expected values to check the build |
| [`html_preview/index.html`](html_preview/index.html) | The clickable preview of both pages (source file). To use it, open the live link above, or download the file and open it in a browser; it works offline, no installation |
| [`screenshots/`](screenshots/) | The preview's two pages; screenshots of the real `.pbix` follow once it is built |

The build kit (the script that prepares `data/`, the Power BI theme, the logo and a step-by-step build guide with exact visual positions) is kept with the full project and isn't needed to explore the report.

## Design choices
- **One colour per cause, everywhere.** Code is dark teal (Product's colour); Coach users and Coach team are aqua and amber (Enablement's). The same colours appear in the memos' story, so a reader moves between them without relearning.
- **People data by experience group only.** No visual shows an individual agent or consultant, in line with works-council practice in Germany.
- **The numbers reconcile.** The preview, the DAX measures and the business case compute cost the same way (full year 2025: €170,111). On the Impact page, the preview and the DAX measures match Module 3's SQL results.
- **Fair before naive.** The Impact page shows each fixed theme's naive change next to its fair change against untouched themes, and judges the targets on the fair one.

## Limitations
- **The preview is an imitation of the Power BI report.** It does not connect to live data and is not the real `.pbix`.
- **The data is synthetic, and the patterns were designed in.** The project shows the method (classification, evaluation, prioritisation, impact measurement), not a real discovery.
- **Results currently use the answer key** (the "perfect classifier" view), as the footer says. After the AI classification runs, the data switches to the AI's labels automatically.
- **Same provider for generator and classifier.** Claude writes and classifies the tickets, which can make accuracy look better than it would on real data. A real-forum reality check is reported separately.
- **AI assistance was used** to prepare the data, measures and preview.

[Back to project](../README.md)
