
import re
from pathlib import Path

import duckdb

PROCESSED = Path("data/processed")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

con = duckdb.connect()
for table in ["dim_customer", "dim_product", "dim_location", "dim_date", "fact_order_item"]:
    con.execute(f"CREATE VIEW {table} AS SELECT * FROM read_csv_auto('{PROCESSED / table}.csv')")

sql_text = Path("sql/02_analysis.sql").read_text(encoding="utf-8")

parts = re.split(r"^-- name:\s*(\w+)\s*$", sql_text, flags=re.MULTILINE)

for name, query in zip(parts[1::2], parts[2::2]):
    result = con.execute(query.strip().rstrip(";")).fetchdf()
    result.to_csv(REPORTS / f"{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(result.to_string(index=False))
