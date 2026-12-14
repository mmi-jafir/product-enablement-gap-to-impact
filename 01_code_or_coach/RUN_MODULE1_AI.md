# Module 1 guide: running the AI steps

Run these after the conversations are written (`data_generation/RUN_STEP4.md`). Same setup as there: open a command window in the project folder (see Part A of that guide). Every command below is typed there.

**Total cost:** under $1 for everything below (Claude Haiku 5.5 for summaries and classification, one Claude Sonnet 5.5 call for theme discovery, Batch API at half price). Prices checked 9 Dec 2026; each run prints its actual cost.

Each AI step has a `--test` option that runs a few tickets first. Use it before every full run.

---

### 1 · Build the final dataset and prepare it (no API)
```
py 01_code_or_coach\data_generation\05_assemble_tables.py
py 01_code_or_coach\data_generation\06_validate_dataset.py
py -m jupyter nbconvert --to notebook --execute --inplace 01_code_or_coach\notebooks\01_prepare_data.ipynb
```

### 2 · Summarise every ticket (step 4)
```
py 01_code_or_coach\step4_summarise.py --test
py 01_code_or_coach\step4_summarise.py
```

### 3 · Discover themes (step 5)
```
py 01_code_or_coach\step5_discover_themes.py
```
**➡️ Upload `codebook\proposed_codebook.csv` and `codebook\discovery_report.md` in the chat.** We curate the codebook together (see `codebook\README.md`) and I give you the final `codebook.csv`.

### 4 · Classify every ticket (step 6)
```
py 01_code_or_coach\step6_classify.py --test
py 01_code_or_coach\step6_classify.py
```

### 5 · Hand-label 150 tickets (before looking at the AI's labels)
```
py 01_code_or_coach\hand_labels.py
```
Open `01_code_or_coach\evaluation\hand_labelling_sheet.xlsx`, fill in the yellow cells (allow about 3–4 hours; it can be split over several sessions), save, then:
```
py 01_code_or_coach\hand_labels.py --import
```

### 6 · Evaluate
```
py -m jupyter nbconvert --to notebook --execute --inplace 01_code_or_coach\notebooks\02_evaluate.ipynb
```
**➡️ Upload `evaluation\accuracy_report.md` and `data\ai\ai_labels_v1.jsonl` in the chat.** I study the mistakes and write `prompts\classify_v2.md`. Then:
```
py 01_code_or_coach\step6_classify.py --version v2
py -m jupyter nbconvert --to notebook --execute --inplace 01_code_or_coach\notebooks\02_evaluate.ipynb
```
