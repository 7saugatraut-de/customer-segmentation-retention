"""Run the SQL files against the database and build the summary tables.

Notes on data limits handled here:
- December 2011 is a partial month (data ends 9 Dec 2011), so it is excluded from monthly trends and retention averages.
- The data starts 1 Dec 2009, so customers first seen in Dec 2009 may have bought before that. The Dec 2009
  cohort is shown but left out of the retention averages.
"""
import json
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "online_retail.db"
SQL = ROOT / "sql"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
q = lambda name: pd.read_sql((SQL / name).read_text(), con)

kpis = q("01_kpis.sql").iloc[0].to_dict()
monthly = q("02_monthly.sql")
rfm = q("03_rfm.sql")
cohort_long = q("04_cohorts.sql")
countries = q("05_countries.sql")
guest = con.execute("SELECT ROUND(SUM(Revenue),2), COUNT(*) FROM sales WHERE CustomerID IS NULL").fetchone()
total = con.execute("SELECT ROUND(SUM(Revenue),2) FROM sales").fetchone()[0]

# ---- customer concentration ----
spend = rfm.sort_values("monetary", ascending=False)["monetary"].reset_index(drop=True)
n = len(spend)
conc = {f"top_{int(p*100)}pct_share": float(spend.head(round(n * p)).sum() / spend.sum()) for p in (0.01, 0.10, 0.20)}
one_time = int((rfm["frequency"] == 1).sum())

# ---- segments ----
order = ["Champions", "Loyal", "Potential Loyalists", "New", "Need Attention",
         "At Risk", "Cannot Lose Them", "Hibernating", "Lost"]
seg = (rfm.groupby("segment").agg(customers=("CustomerID", "size"), revenue=("monetary", "sum"),
                                  avg_recency_days=("recency_days", "mean"), avg_orders=("frequency", "mean"),
                                  avg_spend=("monetary", "mean"))
       .reindex(order).dropna(how="all").reset_index())
seg["customer_share"] = seg["customers"] / seg["customers"].sum()
seg["revenue_share"] = seg["revenue"] / seg["revenue"].sum()

winback = (rfm[rfm["segment"].isin(["At Risk", "Cannot Lose Them"])]
           .sort_values("monetary", ascending=False)
           [["CustomerID", "segment", "recency_days", "frequency", "monetary"]])
winback_value = float(winback["monetary"].sum())

# ---- cohorts ----
size = cohort_long[cohort_long["months_since_first"] == 0].set_index("cohort")["customers"]
cl = cohort_long.copy()
cl["month"] = (pd.PeriodIndex(cl["cohort"], freq="M") + cl["months_since_first"]).astype(str)
cl = cl[cl["month"] <= "2011-11"]                                        # drop the partial December 2011
cl["retention"] = cl["customers"] / cl["cohort"].map(size)
matrix = cl.pivot(index="cohort", columns="months_since_first", values="retention")
avg_cohorts = [c for c in matrix.index if c != "2009-12"]
ret_avg = {k: float(matrix.loc[avg_cohorts, k].dropna().mean()) for k in (1, 3, 6, 12) if k in matrix.columns}

monthly_full = monthly[monthly["month"] <= "2011-11"]

# ---- save ----
monthly_full.to_csv(OUT / "monthly_kpis.csv", index=False)
rfm.to_csv(OUT / "rfm_customers.csv", index=False)
seg.to_csv(OUT / "segments.csv", index=False)
winback.to_csv(OUT / "winback_list.csv", index=False)
matrix.to_csv(OUT / "cohort_retention.csv")
countries.to_csv(OUT / "countries.csv", index=False)
summary = {"kpis": kpis, "guest_revenue": guest[0], "guest_rows": guest[1], "total_revenue": total,
           "concentration": conc, "customers": n, "one_time_customers": one_time,
           "one_time_share": one_time / n, "winback_customers": int(len(winback)), "winback_value": winback_value,
           "retention_avg": ret_avg, "retention_cohorts": f"{avg_cohorts[0]} to {avg_cohorts[-1]}",
           "uk_revenue_share": float(countries.loc[countries.Country == "United Kingdom", "revenue"].sum() / countries["revenue"].sum())}
(OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
print(json.dumps(summary, indent=2, default=float))
print(seg.round(3).to_string())
print(matrix.iloc[:6, :7].round(3).to_string())
