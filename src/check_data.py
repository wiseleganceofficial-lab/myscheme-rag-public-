"""Check data/schemes.csv: right columns, required fields filled, official URLs.
Blank fields are allowed (unknown = blank) but are reported so you know."""
import sys
from datetime import date
from urllib.parse import urlparse
import pandas as pd
from states import STATES

COLUMNS = ["name", "ministry", "benefits", "eligibility", "documents",
           "how_to_apply", "source_url", "date_checked",
           "min_age", "max_age", "states"]  # last 3: blank = no limit / all India
REQUIRED = ["name", "source_url", "date_checked"]
OFFICIAL = (".gov.in", ".nic.in")  # official Indian government domains

path = sys.argv[1] if len(sys.argv) > 1 else "data/schemes.csv"
df = pd.read_csv(path, dtype=str).fillna("")
errors = []

if list(df.columns) != COLUMNS:
    sys.exit(f"Wrong columns.\nExpected: {COLUMNS}\nGot:      {list(df.columns)}")

for name in df["name"][df["name"].str.strip().duplicated()]:
    errors.append(f"Duplicate scheme: {name}")

for i, row in df.iterrows():
    line = i + 2  # +1 for header, +1 for 1-based
    label = row["name"] or f"row {line}"
    for col in REQUIRED:
        if not row[col].strip():
            errors.append(f"line {line} ({label}): '{col}' is required")
    host = urlparse(row["source_url"]).hostname or ""
    if row["source_url"] and not host.endswith(OFFICIAL):
        errors.append(f"line {line} ({label}): source_url is not a .gov.in/.nic.in site")
    try:
        if row["date_checked"]:
            date.fromisoformat(row["date_checked"])
    except ValueError:
        errors.append(f"line {line} ({label}): date_checked must be YYYY-MM-DD")
    for col in ("min_age", "max_age"):
        if row[col].strip() and not row[col].strip().isdigit():
            errors.append(f"line {line} ({label}): {col} must be a whole number")
    for s in filter(None, (x.strip() for x in row["states"].split(";"))):
        if s not in STATES:
            errors.append(f"line {line} ({label}): unknown state '{s}' (see src/states.py)")
    blanks = [c for c in COLUMNS[:6] if c not in REQUIRED and not row[c].strip()]
    if blanks:
        print(f"note: {label} has blank fields: {', '.join(blanks)}")

print(f"\n{len(df)} schemes checked, {len(errors)} errors")
for e in errors:
    print("ERROR:", e)
sys.exit(1 if errors else 0)
