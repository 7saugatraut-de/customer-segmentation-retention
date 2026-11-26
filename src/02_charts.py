"""Static charts for the README, workbook and one-page summary."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF})
S = json.loads((OUT / "summary.json").read_text())

# 1) Segments: share of customers vs share of revenue
seg = pd.read_csv(OUT / "segments.csv")
fig, ax = plt.subplots(figsize=(7.2, 3.9))
y = np.arange(len(seg)); h = 0.38
ax.barh(y - h / 2, seg["customer_share"] * 100, height=h, color=ORANGE, label="Share of customers")
ax.barh(y + h / 2, seg["revenue_share"] * 100, height=h, color=BLUE, label="Share of revenue")
for i, (c, r) in enumerate(zip(seg["customer_share"], seg["revenue_share"])):
    ax.text(c * 100 + 0.8, i - h / 2, f"{c:.0%}", va="center", fontsize=8, color=INK)
    ax.text(r * 100 + 0.8, i + h / 2, f"{r:.0%}", va="center", fontsize=8, color=INK)
ax.set_yticks(y, seg["segment"]); ax.invert_yaxis()
ax.set_xlabel("% of total"); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
ax.set_title("Champions are 25% of customers and 70% of revenue", loc="left", color=INK, fontsize=12, fontweight="bold")
ax.legend(frameon=False, loc="lower right", fontsize=9, labelcolor=INK)
fig.tight_layout(); fig.savefig(OUT / "chart_segments.png", dpi=200); plt.close(fig)

# 2) Customer concentration curve
rfm = pd.read_csv(OUT / "rfm_customers.csv").sort_values("monetary", ascending=False)
x = np.arange(1, len(rfm) + 1) / len(rfm) * 100
cum = rfm["monetary"].cumsum() / rfm["monetary"].sum() * 100
fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.plot(x, cum, color=BLUE, lw=2)
ax.axvline(10, color=INK2, lw=0.8, ls="--")
ax.text(12, 40, f"Top 10% of customers = {S['concentration']['top_10pct_share']:.0%} of revenue\n"
                f"Top 1% = {S['concentration']['top_1pct_share']:.0%}", color=INK, fontsize=9)
ax.set_xlabel("Share of customers (ranked by spend, %)"); ax.set_ylabel("Cumulative share of revenue (%)")
ax.set_title("A small group of customers drives most revenue", loc="left", color=INK, fontsize=12, fontweight="bold")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "chart_concentration.png", dpi=200); plt.close(fig)

# 3) Cohort retention heatmap (first 12 months)
m = pd.read_csv(OUT / "cohort_retention.csv", index_col=0)
m.columns = m.columns.astype(int)
m = m.loc[[c for c in m.index if c <= "2011-10"], 1:12]
m.index = ["2009-12*" if c == "2009-12" else c for c in m.index]
cmap = LinearSegmentedColormap.from_list("blues", ["#eef4fc", "#86b6ef", "#1c5cab"])
fig, ax = plt.subplots(figsize=(7.2, 6.2))
im = ax.imshow(m.values * 100, cmap=cmap, vmin=0, vmax=45, aspect="auto")
ax.set_xticks(range(m.shape[1]), m.columns); ax.set_yticks(range(m.shape[0]), m.index, fontsize=8)
ax.set_xlabel("Months after first order   (*Dec 2009 includes customers who bought before the data starts)"); ax.set_ylabel("First-order month (cohort)")
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        v = m.values[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v*100:.0f}", ha="center", va="center", fontsize=6.5, color="white" if v > 0.28 else INK)
ax.spines[:].set_visible(False)
ax.set_title("% of each month's new customers who ordered again", loc="left", color=INK, fontsize=12, fontweight="bold")
cb = fig.colorbar(im, ax=ax, shrink=0.6); cb.set_label("% returning", color=INK2); cb.outline.set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "chart_cohorts.png", dpi=200); plt.close(fig)

# 4) Monthly active customers: new vs returning
mo = pd.read_csv(OUT / "monthly_kpis.csv")
mo = mo[mo["month"] >= "2010-12"].reset_index(drop=True)   # earlier "new" counts include pre-2009 customers
mo["returning"] = mo["active_customers"] - mo["new_customers"]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
xx = np.arange(len(mo))
ax.bar(xx, mo["returning"], color=BLUE, label="Returning customers", width=0.8)
ax.bar(xx, mo["new_customers"], bottom=mo["returning"], color=ORANGE, label="New customers", width=0.8,
       edgecolor=SURF, linewidth=1)
ax.set_xticks(xx, pd.to_datetime(mo["month"]).dt.strftime("%b %y"), rotation=0, fontsize=8)
ax.set_ylabel("Customers ordering that month"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title("Active customers per month (Dec 2010 to Nov 2011)", loc="left", color=INK, fontsize=12, fontweight="bold")
ax.legend(frameon=False, fontsize=9, labelcolor=INK, loc="upper left")
fig.tight_layout(); fig.savefig(OUT / "chart_monthly.png", dpi=200); plt.close(fig)
print("charts saved")
