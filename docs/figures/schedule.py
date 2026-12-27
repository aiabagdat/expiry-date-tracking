"""Draws fig6_schedule.png. Needs matplotlib."""
from datetime import date, timedelta
from pathlib import Path

import matplotlib.dates as dates
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASELINE, CRITICAL, OTHER = "#5a9a68", "#c0533f", "#6f8fbf"
START = date(2026, 12, 21)
# Name, first week, last week (0 is Week 3), colour.
TASKS = [
    ("Baseline: weekly audit, returns (items 16, 17)", 0, 3, BASELINE),
    ("Requirements and risks (items 26, 3)", 0, 0, OTHER),
    ("Design and ADRs (items 18, 19)", 1, 1, OTHER),
    ("Scanner proof of concept (item 27)", 1, 1, OTHER),
    ("Login, registration, daily list (items 9, 5, 6)", 1, 2, CRITICAL),
    ("Product import, perishables (items 4, 20)", 2, 2, CRITICAL),
    ("Sales, exchange list, Telegram (items 12, 7, 13)", 3, 3, OTHER),
    ("Deployment, backup, training (items 22, 28, 23)", 3, 3, CRITICAL),
    ("Tests (item 10)", 2, 5, OTHER),
    ("Owner report, performance (items 8, 15)", 4, 4, OTHER),
    ("Pilot and comparison (items 11, 24)", 4, 7, CRITICAL),
    ("Final package (item 25)", 6, 7, OTHER),
]
HOURS = [12, 31, 29, 34, 14, 4]

plt.rcParams["font.family"] = "Times New Roman"
figure, axes = plt.subplots(figsize=(10, 5.2))
weeks = [dates.date2num(START + timedelta(weeks=n)) for n in range(9)]
for row, (_, first, last, colour) in enumerate(TASKS):
    axes.barh(row, weeks[last + 1] - weeks[first], left=weeks[first], color=colour, height=0.6)
axes.set_yticks(range(len(TASKS)), [task[0] for task in TASKS], fontsize=10)
axes.set_xticks(weeks, [f"{dates.num2date(w):%-d %b}" for w in weeks], fontsize=9.5)
axes.set_xlim(weeks[0], weeks[-1])
axes.set_ylim(len(TASKS) - 0.4, -0.8)
axes.grid(axis="x", color="#cccccc", linewidth=0.7)
axes.set_axisbelow(True)
axes.spines[["top", "right"]].set_visible(False)
labels = [(weeks[n] + 3.5, f"Week {n + 3}\n{hours} h") for n, hours in enumerate(HOURS)]
for x, text in [*labels, (weeks[7], "Weeks 9 to 10\n6 h")]:
    axes.text(x, -1, text, ha="center", va="bottom", fontsize=9.5)
axes.legend(
    handles=[Patch(color=CRITICAL, label="Critical path"), Patch(color=OTHER, label="Other work"),
             Patch(color=BASELINE, label="Baseline measurement")],
    loc="lower left", fontsize=9.5,
)
figure.tight_layout()
figure.savefig(Path(__file__).with_name("fig6_schedule.png"), dpi=200)
