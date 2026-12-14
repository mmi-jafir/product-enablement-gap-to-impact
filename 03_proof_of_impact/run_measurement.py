"""
Runs the Module 3 measurement: every SQL file in sql/, in order, in DuckDB.

Each block in a SQL file that starts with "-- result: <name>" is one result
table. It is printed and saved as results/<name>.csv, ready for the impact
readout and the Power BI Impact page. Definitions: docs/metric_definitions.md.

How to run (from the repo root):
    pip install duckdb pandas
    python 03_proof_of_impact/run_measurement.py
"""
import os
import re
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RESULTS = HERE / "results"

os.chdir(REPO)                 # the SQL files use paths from the repo root
RESULTS.mkdir(exist_ok=True)
con = duckdb.connect()         # in memory: the CSV files stay the single source

for sql_file in sorted((HERE / "sql").glob("*.sql")):
    text = sql_file.read_text(encoding="utf-8")
    blocks = re.split(r"^-- result: (\w+)\s*$", text, flags=re.M)
    con.execute(blocks[0])                              # set-up part (views), if any
    for name, query in zip(blocks[1::2], blocks[2::2]):
        df = con.execute(query).df()
        df.to_csv(RESULTS / f"{name}.csv", index=False)
        print(f"\n=== {name}  ({sql_file.name})")
        print(df.to_string(index=False))

print(f"\nResults saved in {RESULTS.relative_to(REPO)}/")
