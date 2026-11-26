"""Clean the raw UCI Online Retail II file and load it into a SQLite database (data/online_retail.db, table `sales`).

Cleaning rules:
- drop exact duplicate rows
- drop orders that were later cancelled in full (same customer, product and quantity, cancelled within 1 day)
- drop cancellation lines (invoice starts with "C"), zero or negative quantities and prices
- drop non-product lines (postage, fees, manual adjustments) and non-standard product codes
"""
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = pd.concat(pd.read_excel(ROOT / "data" / "online_retail_II.xlsx", sheet_name=None,
                              dtype={"StockCode": str, "Invoice": str}).values(), ignore_index=True)
raw.columns = [c.strip().replace(" ", "") for c in raw.columns]
df = raw.drop_duplicates()

is_c = df["Invoice"].str.startswith("C")
canc = df[is_c & df["CustomerID"].notna()].assign(Qty=lambda x: -x["Quantity"])
pos = df[~is_c & df["CustomerID"].notna()].reset_index()
m = canc.merge(pos, left_on=["CustomerID", "StockCode", "Qty"], right_on=["CustomerID", "StockCode", "Quantity"],
               suffixes=("_c", ""))
m = m[(m["InvoiceDate"] <= m["InvoiceDate_c"]) & (m["InvoiceDate_c"] - m["InvoiceDate"] <= pd.Timedelta(days=1))]
m = m.sort_values("InvoiceDate").drop_duplicates(["Invoice_c", "StockCode", "Qty"], keep="last")
df = df.drop(index=list(set(m["index"])))

df = df[~df["Invoice"].str.startswith("C")]
df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]
non_product = {"POST", "D", "M", "C2", "DOT", "BANK CHARGES", "AMAZONFEE", "S", "PADS", "B", "CRUK",
               "ADJUST", "ADJUST2", "TEST001", "TEST002", "SP1002"}
df = df[~df["StockCode"].str.upper().isin(non_product)]
df = df[df["StockCode"].str.match(r"^\d{5}")]
df["Revenue"] = df["Quantity"] * df["Price"]
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"]).dt.strftime("%Y-%m-%d %H:%M:%S")
df["CustomerID"] = df["CustomerID"].astype("Int64")

cols = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "CustomerID", "Country", "Revenue"]
con = sqlite3.connect(ROOT / "data" / "online_retail.db")
df[cols].to_sql("sales", con, if_exists="replace", index=False)
con.execute("CREATE INDEX IF NOT EXISTS ix_cust ON sales(CustomerID)")
con.execute("CREATE INDEX IF NOT EXISTS ix_date ON sales(InvoiceDate)")
con.commit()
print("rows:", con.execute("SELECT COUNT(*) FROM sales").fetchone()[0],
      "| revenue:", round(con.execute("SELECT SUM(Revenue) FROM sales").fetchone()[0], 2))
con.close()
