"""Clean the raw cost log and load it into SQLite."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
projects = pd.read_csv(ROOT / "data/raw/projects.csv")
raw = pd.read_csv(ROOT / "data/raw/daily_costs_raw.csv", dtype=str)
log = {"raw rows": len(raw)}

df = raw.drop_duplicates().copy()
log["exact duplicates removed"] = len(raw) - len(df)

# three date styles -> one real date
def parse_date(s):
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%y"):
        d = pd.to_datetime(s, format=f, errors="coerce")
        if pd.notna(d):
            return d
    return pd.NaT
df["date"] = df["date"].map(parse_date)

# site spellings -> project_id
key = lambda s: s.str.strip().str.lower().str.replace("fctory", "factory")
ids = dict(zip(key(projects["project_name"]), projects["project_id"]))
df["project_id"] = key(df["site"]).map(ids)
log["rows with an unknown site"] = int(df["project_id"].isna().sum())

df["cost_type"] = df["cost_type"].str.strip().str.title()
for c in ("workers", "ot_hours", "sft_done"):
    df[c] = pd.to_numeric(df[c])
df["amount_tk"] = pd.to_numeric(df["amount_tk"].str.replace(",", ""))

# a missing amount is filled with that site's median for the same cost type, and flagged
miss = df["amount_tk"].isna()
df["amount_estimated"] = miss.astype(int)
df["amount_tk"] = df["amount_tk"].fillna(df.groupby(["project_id", "cost_type"])["amount_tk"].transform("median"))
log["missing amounts filled with the median"] = int(miss.sum())
log["clean rows"] = len(df)

clean = df[["date", "project_id", "cost_type", "workers", "ot_hours", "sft_done", "amount_tk", "amount_estimated"]]
clean = clean.sort_values(["project_id", "date", "cost_type"])
assert clean[["date", "project_id", "amount_tk"]].notna().all().all()
assert not clean.duplicated(["date", "project_id", "cost_type"]).any()

out = ROOT / "data/clean"; out.mkdir(exist_ok=True)
clean.to_csv(out / "daily_costs.csv", index=False, date_format="%Y-%m-%d")
with sqlite3.connect(out / "projects.db") as db:
    projects.to_sql("projects", db, if_exists="replace", index=False)
    clean.assign(date=clean["date"].dt.strftime("%Y-%m-%d")).to_sql("daily_costs", db, if_exists="replace", index=False)
for k, v in log.items():
    print(f"{k:42s}{v:>6}")
