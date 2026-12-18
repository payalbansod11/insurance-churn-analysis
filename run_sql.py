"""
Load the CSV files into a SQLite database and run every query in
02_churn_analysis.sql. Results are printed and saved to sql/query_results.md.

Usage (from the project folder):
    python sql/run_sql.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "sql" / "insurance.db"
DATA = ROOT / "data"

con = sqlite3.connect(DB)
con.executescript((ROOT / "sql" / "01_create_tables.sql").read_text())
for table in ["customers", "policies", "claims", "service_tickets"]:
    df = pd.read_csv(DATA / f"{table}.csv")
    df.to_sql(table, con, if_exists="append", index=False)

sql_text = (ROOT / "sql" / "02_churn_analysis.sql").read_text()
blocks = re.split(r"\n(?=-- Q\w+:)", sql_text)
md = ["# SQL query results\n",
      "Produced by `python sql/run_sql.py` on the synthetic dataset in `data/`.\n"]
for block in blocks:
    m = re.match(r"-- (Q\w+): (.*)", block.strip())
    if not m:
        continue
    qid, title = m.groups()
    statements = [s.strip() for s in block.split(";") if s.strip() and
                  not all(l.strip().startswith("--") or not l.strip() for l in s.splitlines())]
    for stmt in statements:
        if re.match(r"^(--.*\n)*\s*(SELECT|WITH)", stmt, re.I | re.S):
            df = pd.read_sql_query(stmt, con)
            print(f"\n{qid}: {title}\n{df.to_string(index=False)}")
            md += [f"\n## {qid}: {title}\n", df.to_markdown(index=False), ""]
        else:
            con.executescript(stmt + ";")
(ROOT / "sql" / "query_results.md").write_text("\n".join(md))
con.close()
print(f"\nSaved results to {ROOT / 'sql' / 'query_results.md'}")
