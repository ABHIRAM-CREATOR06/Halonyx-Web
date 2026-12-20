"""Render the project language distribution chart.

Requires matplotlib. Run from the repository root with
python scripts/render-language-distribution.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "charts"
OUTPUT.mkdir(parents=True, exist_ok=True)

halonyx = {
    "JavaScript": 43.06, "CSS": 14.00, "JSON": 13.65, "YARA": 13.08,
    "HTML": 6.84, "YAML": 0.79, "Windows Batch": 0.41, "SQL": 0.12,
}
# Normalize using the sum of the supplied, rounded, non-Markdown values.
total = sum(halonyx.values())
halonyx = {name: value / total * 100 for name, value in halonyx.items()}
pulse = {"Rust": 99.28, "PowerShell": 0.72}
atlas = {
    "TypeScript": 41.0, "JSON": 23.4, "TSX (React)": 17.2, "HTML": 11.1,
    "CSS": 6.0, "Shell": 0.5, "Windows Batch": 0.4, "YAML": 0.3,
    "Nginx Configuration": 0.1,
}
projects = [("Halonyx", halonyx, "#FFFFFF"), ("Pulse", pulse, "#B8B8B8"),
            ("Atlas", atlas, "#666666")]
languages = sorted(
    set().union(*(data.keys() for _, data, _ in projects)),
    key=lambda name: max(data.get(name, 0) for _, data, _ in projects),
    reverse=True,
)
assert abs(sum(halonyx.values()) - 100) < 1e-9
assert abs(sum(pulse.values()) - 100) < 1e-9
assert abs(sum(atlas.values()) - 100) < 1e-9

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "svg.fonttype": "none",
    "svg.hashsalt": "halonyx-language-distribution",
    "figure.facecolor": "black",
    "savefig.facecolor": "black",
})

# Layout coordinates are in design units, with the origin at the top left.
width, height = 1320, 1060
fig = plt.figure(figsize=(width / 100, height / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, width)
ax.set_ylim(height, 0)
ax.axis("off")
white, muted, grid = "#FFFFFF", "#B8B8B8", "#303030"


def label(x, y, value, size=17, color=white, weight="normal", **kwargs):
    ax.text(x, y, value, fontsize=size * 0.72, color=color, weight=weight,
            va="center", parse_math=False, **kwargs)


def line(x1, y1, x2, y2, color=grid, thickness=0.6):
    ax.plot([x1, x2], [y1, y2], color=color, linewidth=thickness,
            solid_capstyle="butt", zorder=0)


label(42, 43, "PROGRAMMING LANGUAGES ACROSS HALONYX, PULSE & ATLAS",
      29, weight="bold")
label(42, 94, "Languages & formats", 17, muted)
for x, (name, _, color) in zip((815, 965, 1080), projects):
    ax.add_patch(Rectangle((x, 85), 19, 13, facecolor=color, edgecolor="none"))
    label(x + 28, 92, name, 16)
line(42, 119, 1278, 119)

left, right = 330, 1172
top, row = 163, 54
bottom = top + len(languages) * row
label(42, 143, "Programming Language / Format", 15, muted)
for tick in range(0, 101, 20):
    x = left + (right - left) * tick / 100
    label(x, 143, str(tick), 15, muted, ha="center")
    line(x, top, x, bottom)

for index, name in enumerate(languages):
    y = top + index * row
    label(42, y + row / 2, name, 18)
    for series, (_, values, color) in enumerate(projects):
        if name not in values:
            continue
        value = values[name]
        bar_y = y + 6 + series * 14
        length = (right - left) * value / 100
        ax.add_patch(Rectangle((left, bar_y), length, 10,
                               facecolor=color, edgecolor="none"))
        precision = 1 if series == 2 else 2
        label(left + length + 8, bar_y + 5, f"{value:.{precision}f}%", 14)
    line(42, y + row, 1278, y + row, thickness=0.45)

label((left + right) / 2, bottom + 25, "Share within project (%)", 18,
      ha="center")
line(42, bottom + 48, 1278, bottom + 48)
label(42, bottom + 69,
      "Halonyx and Pulse: distribution by lines of code. Atlas: distribution by tracked file size. Markdown excluded from Halonyx.",
      15, muted)
label(42, bottom + 92,
      "Each project has its own denominator. TypeScript and TSX together account for 58.2% of Atlas.",
      15, muted)

fig.savefig(OUTPUT / "language-distribution.png", dpi=300,
            metadata={"Title": "Programming languages across Halonyx, Pulse & Atlas"})
fig.savefig(OUTPUT / "language-distribution.svg",
            metadata={"Date": None, "Title": "Programming languages across Halonyx, Pulse & Atlas"})
plt.close(fig)
