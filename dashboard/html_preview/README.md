# HTML preview of the Power BI report
 
**A clickable preview of the Spendstone dashboard, so you can explore it without Power BI.**
 
> **[Open the live preview](https://mmi-jafir.github.io/product-enablement-gap-to-impact/dashboard/html_preview/)** (best on a laptop screen)
 
| Diagnose (Module 1) | Impact (Module 3, illustrative) |
|---|---|
| ![Diagnose page](../screenshots/html_preview_diagnose.png) | ![Impact page](../screenshots/html_preview_impact.png) |
 
*Screenshots of the HTML preview, not of the real Power BI file.*
 
## What it shows
- **Diagnose:** why customers raise tickets, and whether Product (Code) or Enablement (Coach) should fix the cause.
- **Impact:** how the fixes would show up in the numbers. This page is a placeholder until Module 3 is built.
 
Use the page tabs and filters at the top, and hover over charts for exact numbers.
 
## How it was built
`dashboard/prepare_powerbi_data.py` creates the Power BI tables and refreshes this preview, so both show the same numbers. It is plain HTML, CSS and JavaScript, hosted on GitHub Pages.
 
## Limitations
- This is an imitation of the Power BI report. It does not connect to live data.
- The data is synthetic and the patterns were designed in, so the project shows the method, not a real discovery.
- Diagnose results currently use the answer key (a "perfect classifier" view) and switch to the AI's labels after the classification runs.
- Claude writes and classifies the tickets, which can make accuracy look better than on real data.
- AI assistance was used to build the preview.
 
[Back to dashboard](../README.md) · [Back to project](../../README.md)
 
