"""One-page PDF summary."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
S = json.loads((OUT / "summary.json").read_text())
k, c, r = S["kpis"], S["concentration"], S["retention_avg"]
INK, INK2, BLUE = "#0b0b0b", "#52514e", "#1c5cab"
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
fig = plt.figure(figsize=(8.5, 11))
def t(x, y, s, **kw): fig.text(x, y, s, color=kw.pop("color", INK), va="top", **kw)

t(0.07, 0.965, "Customer Analytics: Segmentation and Retention", fontsize=18, fontweight="bold")
t(0.07, 0.933, "Saugat Raut  |  github.com/7saugatraut-de/customer-segmentation-retention  |  SQL, Python, Excel", fontsize=9.5, color=INK2)
t(0.07, 0.905, "Question", fontsize=11.5, fontweight="bold", color=BLUE)
t(0.07, 0.885, "Who are the retailer's most valuable customers, how many come back after their first order,\n"
               "and which high-value customers are slipping away?", fontsize=10)

kp = [(f"{c['top_10pct_share']:.0%}", "of revenue from the top\n10% of customers"),
      (f"{r['1']:.0%}", "of new customers order\nagain the next month"),
      (f"£{S['winback_value']/1e6:.2f}M", f"past spend of {S['winback_customers']:,} at-risk\ncustomers to win back")]
for i, (big, small) in enumerate(kp):
    x = 0.07 + i * 0.30
    t(x, 0.835, big, fontsize=24, fontweight="bold", color=BLUE); t(x, 0.792, small, fontsize=9.5, color=INK2)

ax = fig.add_axes([0.06, 0.45, 0.88, 0.32]); ax.imshow(mpimg.imread(OUT / "chart_segments.png")); ax.axis("off")

t(0.07, 0.435, "What I did", fontsize=11.5, fontweight="bold", color=BLUE)
steps = [
    f"1.  Wrote SQL (SQLite) on about 1 million cleaned sales lines: {int(k['customers']):,} customers, {int(k['orders']):,} orders, £{k['revenue']/1e6:.1f}M revenue.",
    "2.  Scored every customer on Recency, Frequency and Monetary value (RFM, quintiles) and grouped them into\n      9 segments such as Champions, At Risk and Lost.",
    "3.  Built monthly cohorts to measure how many new customers come back 1 to 12 months later.",
    "4.  Measured revenue concentration, one-time buyers and the country mix, then checked every number\n      with an independent script.",
]
y = 0.41
for s in steps:
    t(0.07, y, s, fontsize=9.3); y -= 0.034 if "\n" not in s else 0.046

t(0.07, y - 0.006, "Findings and recommendations", fontsize=11.5, fontweight="bold", color=BLUE)
rec = [
    f"•  Champions are 25% of customers but 70% of revenue, and the top 1% alone bring {c['top_1pct_share']:.0%}. Protect these accounts first.",
    f"•  {S['one_time_customers']:,} customers ({S['one_time_share']:.0%}) ordered only once, and about {1-r['1']:.0%} of new customers do not return\n    the next month. A second-order offer after the first purchase is the clearest growth lever.",
    f"•  {S['winback_customers']:,} customers in the At Risk and Cannot Lose Them groups last ordered about a year ago and\n    spent £{S['winback_value']/1e6:.2f}M in total. A ranked win-back list is in the workbook.",
    f"•  The United Kingdom is {S['uk_revenue_share']:.0%} of revenue, so the business depends heavily on one market.",
]
y -= 0.03
for s in rec:
    t(0.07, y, s, fontsize=9.3); y -= 0.034 if "\n" not in s else 0.048
t(0.07, y - 0.01, f"Limits: {S['guest_revenue']/S['total_revenue']:.0%} of revenue came from guest orders without a customer ID and is excluded; "
                  "data ends 9 Dec 2011, so December 2011\nis left out of trends; customers first seen in Dec 2009 may have bought earlier.",
  fontsize=8.5, color=INK2)
fig.savefig(OUT / "Customer_Analytics_Summary.pdf"); fig.savefig(OUT / "Customer_Analytics_Summary.png", dpi=110)
print("saved one-pager")
