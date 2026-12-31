"""CSV ko SQLite me load karke sql/queries.sql chalata hai."""
from pathlib import Path
import sqlite3, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "sql_results"
OUT.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(ROOT / "outputs" / "healthcare.db")
for t in ["patients", "doctors", "departments", "visits"]:
    pd.read_csv(ROOT / "data" / "clean" / f"{t}.csv").to_sql(t, con, if_exists="replace", index=False)

for block in (ROOT / "sql" / "queries.sql").read_text().split("-- name: ")[1:]:
    name, query = block.split("\n", 1)
    df = pd.read_sql(query, con)
    df.to_csv(OUT / f"{name.strip()}.csv", index=False)
    print(f"\n== {name.strip()} ==\n{df.head(8).to_string(index=False)}")
con.close()
