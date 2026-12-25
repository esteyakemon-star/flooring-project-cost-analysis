# Flooring project cost analysis

Which projects earn less than they should, why, and how early could we have known?

A small end-to-end data analysis: a messy daily cost log is cleaned with **Pandas**, loaded into **SQLite**, questioned with **SQL**, and answered with three charts.

> **About the data:** every site, amount and date here is made up. I built it to look like the daily site reports I work with as an automation engineer, because real company figures can't be published.

## What the data says

**1. Two of the ten projects earned clearly less.** Car Park G made 32.5% and Hospital E 35.3%. The other eight made between 38.9% and 53.0%.

![Profit margin by project](charts/margin_by_project.png)

**2. The main reason is material, not labour.** Hospital E used 22.9% more material per sft than similar projects, and Car Park G 19.4% more. Together that is about Tk 8.3 lakh of extra cost.

![Material cost against similar projects](charts/material_vs_peers.png)

**3. It was visible in the first week.** By working day 5, Hospital E was already at Tk 120.5 per sft. The other five PU projects were between 92 and 103.

![Running material cost per sft](charts/early_warning.png)

**What I would do with this:** compare each site's running material cost per sft with similar projects every day, and send an alert after day 5 if it is more than 10% higher.

## How it works

| Step | File | What it does |
|---|---|---|
| 1 | [`src/01_make_sample_data.py`](src/01_make_sample_data.py) | Creates 10 projects and 870 messy cost rows |
| 2 | [`src/02_clean.py`](src/02_clean.py) | Removes duplicates, fixes dates and site names, fills gaps, loads SQLite |
| 3 | [`sql/`](sql) | Profit per project, material against peers, monthly cost with running totals |
| 4 | [`src/03_charts.py`](src/03_charts.py) | Draws the three charts |

The whole analysis is also in one notebook: [`analysis.ipynb`](analysis.ipynb).

### Problems fixed while cleaning

| Problem | What I did |
|---|---|
| 35 rows were exact duplicates | Removed them |
| Dates came in three styles | Converted all to one real date |
| Site names had different spellings, cases and spaces | Matched them to a project ID |
| 12 amounts were missing | Filled with that site's median for the same cost type, and marked in `amount_estimated` |

## Run it

```bash
pip install -r requirements.txt
python src/01_make_sample_data.py
python src/02_clean.py
python src/03_charts.py
```

## Skills used

SQL (CTEs, joins, window functions) · Pandas · data cleaning · SQLite · Matplotlib · turning numbers into a decision

## Limits

- The data is simulated, so the findings show the method, not a real business.
- "Similar projects" means the same floor type only. Site condition and thickness are not considered.
- Filling gaps with the median hides unusual days. There are only 12 such rows.

---

Part of my learning path into data analysis and data engineering, built with AI assistance (Claude). By [Esteyak Emon](https://github.com/esteyakemon-star).
