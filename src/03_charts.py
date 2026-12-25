"""Draw the three charts used in the README."""
from pathlib import Path
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
db = sqlite3.connect(ROOT / "data/clean/projects.db")
sql = lambda name: pd.read_sql((ROOT / "sql" / f"{name}.sql").read_text(), db)
INK, MUTED, GRID, BLUE, ORANGE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#f47230", "#c9c9c9"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 11, "text.color": INK,
                     "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": INK, "savefig.dpi": 160})

def bars(df, value, title, sub, fmt, focus, path, xlabel):
    fig, ax = plt.subplots(figsize=(9, 4.9))
    df = df.iloc[::-1]
    ax.barh(df["project_name"], df[value], height=.55, color=[ORANGE if n in focus else BLUE for n in df["project_name"]])
    span = df[value].max() - min(0, df[value].min())
    for y, v in enumerate(df[value]):
        ax.text(v + span * .012 * (1 if v >= 0 else -1), y, fmt.format(v), va="center", ha="left" if v >= 0 else "right")
    ax.axvline(0, color=MUTED, lw=1)
    ax.margins(x=.12); ax.xaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(length=0)
    ax.set_xlabel(xlabel, color=MUTED)
    fig.text(.015, .955, title, fontsize=15, fontweight="bold"); fig.text(.015, .905, sub, color=MUTED)
    fig.subplots_adjust(left=.19, right=.97, top=.86, bottom=.12); fig.savefig(ROOT / "charts" / path); plt.close(fig)

(ROOT / "charts").mkdir(exist_ok=True)
watch = {"Hospital E", "Car Park G"}
bars(sql("project_profit"), "margin_pct", "Two projects earned clearly less than the rest",
     "Profit margin by project. Orange: the two projects with the lowest margin. Sample data.", "{:.1f}%", watch, "margin_by_project.png", "Margin, % of contract value")
bars(sql("material_vs_peers"), "pct_over_peers", "Both of them used about a fifth more material",
     "Material cost per sft against other projects with the same floor type. Sample data.", "{:+.1f}%", watch, "material_vs_peers.png", "% above or below similar projects")

d = pd.read_sql("""SELECT project_name, floor_type, date, SUM(sft_done) sft, SUM(CASE WHEN cost_type='Material' THEN amount_tk END) mat
                   FROM daily_costs JOIN projects USING(project_id) WHERE floor_type='PU' GROUP BY project_name, date ORDER BY date""", db)
fig, ax = plt.subplots(figsize=(9, 4.9))
for name, g in d.groupby("project_name"):
    per_sft = (g["mat"].cumsum() / g["sft"].cumsum()).reset_index(drop=True); per_sft.index += 1
    hot = name == "Hospital E"
    ax.plot(per_sft.index, per_sft, color=ORANGE if hot else GREY, lw=2, zorder=3 if hot else 2)
    if hot:
        ax.text(per_sft.index[-1] + .5, per_sft.iloc[-1], "Hospital E", va="center", fontweight="bold")
        last = per_sft
ax.text(38.3, 103.4, "Other PU projects", color=MUTED, ha="right")
ax.set_ylim(80, 135); ax.set_xlim(1, 42); ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(length=0)
ax.set_xlabel("Working day", color=MUTED); ax.set_ylabel("Material cost so far, Tk per sft", color=MUTED)
fig.text(.015, .955, "The problem was visible in the first week", fontsize=15, fontweight="bold")
fig.text(.015, .905, "Running material cost per sft, PU floor projects. Sample data.", color=MUTED)
fig.subplots_adjust(left=.09, right=.97, top=.86, bottom=.12); fig.savefig(ROOT / "charts/early_warning.png")
print(d.groupby("project_name").size().to_dict(), "| Hospital E after 5 days:", round(last[5], 1))
