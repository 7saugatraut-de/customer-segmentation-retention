"""Independent cross-check: recompute the headline numbers with pandas only (no SQL) and compare."""
import json
import numpy as np
import pandas as pd
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
S = json.loads((OUT / "summary.json").read_text())
con = sqlite3.connect(f"file:{ROOT / 'data' / 'online_retail.db'}?mode=ro", uri=True)
df = pd.read_sql("SELECT * FROM sales", con)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
cust = df[df["CustomerID"].notna()]
ok = True
def check(name, a, b, tol):
    global ok
    good = abs(float(a) - float(b)) <= tol; ok &= good
    print(f"{'OK ' if good else 'BAD'} {name}: independent={float(a):.4f} pipeline={float(b):.4f}")

check("customers", cust.CustomerID.nunique(), S["kpis"]["customers"], 0)
check("orders", cust.Invoice.nunique(), S["kpis"]["orders"], 0)
check("revenue", cust.Revenue.sum(), S["kpis"]["revenue"], 0.01)
check("guest revenue", df[df.CustomerID.isna()].Revenue.sum(), S["guest_revenue"], 0.01)

per = cust.groupby("CustomerID").agg(spend=("Revenue", "sum"), orders=("Invoice", "nunique"), last=("InvoiceDate", "max"))
s = per.spend.sort_values(ascending=False).to_numpy()
check("top 10% share", s[:round(len(s) * 0.10)].sum() / s.sum(), S["concentration"]["top_10pct_share"], 1e-9)
check("top 1% share", s[:round(len(s) * 0.01)].sum() / s.sum(), S["concentration"]["top_1pct_share"], 1e-9)
check("one-time customers", (per.orders == 1).sum(), S["one_time_customers"], 0)

rfm = pd.read_csv(OUT / "rfm_customers.csv").set_index("CustomerID")
rec = (pd.Timestamp("2011-12-10") - per["last"]).dt.total_seconds() / 86400
check("recency days (max diff)", (np.floor(rec) - rfm.loc[per.index, "recency_days"]).abs().max(), 0, 0)
check("frequency (max diff)", (per.orders - rfm.loc[per.index, "frequency"]).abs().max(), 0, 0)
check("segments cover every customer", rfm.segment.notna().sum(), len(per), 0)
wb = rfm[rfm.segment.isin(["At Risk", "Cannot Lose Them"])]
check("win-back spend", wb.monetary.sum(), S["winback_value"], 0.01)

# cohort: month-1 retention for the Jan 2011 cohort, recomputed
cust = cust.assign(m=cust.InvoiceDate.dt.to_period("M"))
first = cust.groupby("CustomerID").m.min()
jan = first[first == pd.Period("2011-01")].index
back = cust[(cust.CustomerID.isin(jan)) & (cust.m == pd.Period("2011-02"))].CustomerID.nunique()
coh = pd.read_csv(OUT / "cohort_retention.csv", index_col=0)
check("Jan 2011 cohort month-1 retention", back / len(jan), coh.loc["2011-01", "1"], 1e-9)
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
