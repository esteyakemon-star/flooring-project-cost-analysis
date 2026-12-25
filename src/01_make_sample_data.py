"""Create the sample data. Every site, person and amount here is made up.

The files are messy on purpose (mixed date styles, name spellings, duplicate
rows, missing values) because that is what site reports look like in practice.
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
rng = np.random.default_rng(42)

SITES = [  # name, floor type, area (sft), contract rate (Tk/sft), start, planned days, material overuse, overtime habit
    ("Pharma Plant A", "PU", 42000, 185, "2026-07-04", 45, 1.02, 0.6),
    ("Food Factory B", "PU", 28000, 190, "2026-07-11", 35, 1.04, 0.9),
    ("Garments Unit C", "Epoxy", 55000, 95, "2026-07-18", 40, 1.03, 0.7),
    ("Warehouse D", "Epoxy", 70000, 88, "2026-08-01", 42, 1.05, 0.8),
    ("Hospital E", "PU", 18000, 210, "2026-08-08", 30, 1.24, 2.4),
    ("Beverage Plant F", "PU", 36000, 180, "2026-08-15", 40, 1.03, 0.8),
    ("Car Park G", "Epoxy", 48000, 92, "2026-08-22", 35, 1.22, 1.3),
    ("Textile Mill H", "Epoxy", 62000, 90, "2026-09-05", 45, 1.02, 2.1),
    ("Laboratory I", "PU", 12000, 230, "2026-09-12", 22, 1.01, 0.5),
    ("Cold Store J", "PU", 24000, 195, "2026-09-19", 30, 1.06, 1.0),
]
MATERIAL_TK_PER_SFT = {"PU": 96, "Epoxy": 44}
CREW_SFT_PER_DAY = {"PU": 95, "Epoxy": 160}
DAILY_WAGE, FOOD, OT_RATE = 850, 200, 130

projects, rows = [], []
for i, (name, kind, area, rate, start, days, overuse, ot_habit) in enumerate(SITES, 1):
    projects.append(dict(project_id=f"P{i:02d}", project_name=name, floor_type=kind, area_sft=area,
                         contract_rate_tk=rate, start_date=start, planned_days=days))
    crew = max(3, round(area / days / CREW_SFT_PER_DAY[kind]))
    plan_day, done, day = area / days, 0.0, pd.Timestamp(start)
    while done < area:
        if day.dayofweek != 4:  # Friday is the weekly holiday
            present = int(np.clip(rng.normal(crew, 0.8), 2, crew + 2))
            sft = min(area - done, max(0, rng.normal(plan_day * present / crew * 1.12, plan_day * 0.22)))
            done += sft
            ot = round(float(np.clip(rng.gamma(2, ot_habit / 2), 0, 6)), 1)
            rows.append([day, name, "Labour", present, ot, round(sft), present * (DAILY_WAGE + FOOD) + round(present * ot * OT_RATE)])
            rows.append([day, name, "Material", None, None, None, round(sft * MATERIAL_TK_PER_SFT[kind] * overuse * rng.normal(1, .05))])
            if rng.random() < .35:
                rows.append([day, name, "Transport", None, None, None, int(rng.integers(8, 45)) * 100])
        day += pd.Timedelta(days=1)

costs = pd.DataFrame(rows, columns=["date", "site", "cost_type", "workers", "ot_hours", "sft_done", "amount_tk"])

# --- make it messy, the way chat reports are ---
styles = ["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%y"]
costs["date"] = [d.strftime(styles[k]) for d, k in zip(costs["date"], rng.integers(0, 3, len(costs)))]
def misspell(s):
    r = rng.random()
    return s.upper() if r < .08 else f" {s} " if r < .16 else s.replace("Factory", "Fctory").replace("Plant", "plant") if r < .24 else s
costs["site"] = costs["site"].map(misspell)
costs["cost_type"] = [c if rng.random() > .1 else c.lower() for c in costs["cost_type"]]
costs["amount_tk"] = [f"{a:,}" if rng.random() < .3 else str(a) for a in costs["amount_tk"]]
costs.loc[costs.sample(12, random_state=1).index, "amount_tk"] = ""
costs = pd.concat([costs, costs.sample(35, random_state=2)]).sample(frac=1, random_state=3)

RAW.mkdir(parents=True, exist_ok=True)
pd.DataFrame(projects).to_csv(RAW / "projects.csv", index=False)
costs.to_csv(RAW / "daily_costs_raw.csv", index=False)
print(len(projects), "projects,", len(costs), "raw cost rows")
