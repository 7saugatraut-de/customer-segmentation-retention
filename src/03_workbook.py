"""Excel workbook: summary, segments, win-back list, cohort retention, monthly KPIs, countries, all customers."""
import json
import pandas as pd
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
S = json.loads((OUT / "summary.json").read_text())
seg = pd.read_csv(OUT / "segments.csv"); wb_list = pd.read_csv(OUT / "winback_list.csv")
coh = pd.read_csv(OUT / "cohort_retention.csv", index_col=0); mo = pd.read_csv(OUT / "monthly_kpis.csv")
ctry = pd.read_csv(OUT / "countries.csv"); rfm = pd.read_csv(OUT / "rfm_customers.csv")
HEAD = PatternFill("solid", fgColor="1C5CAB"); HF = Font(bold=True, color="FFFFFF")

def header(ws, row, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(row=row, column=j, value=c); x.fill = HEAD; x.font = HF
        x.alignment = Alignment(wrap_text=True, vertical="center")
def widths(ws, w):
    for j, v in enumerate(w, 1): ws.column_dimensions[get_column_letter(j)].width = v
def img(p, scale=0.45):
    i = XLImage(str(p)); i.width, i.height = i.width * scale, i.height * scale; return i
def table(ws, df, start=1, fmts=None):
    header(ws, start, list(df.columns))
    for r in df.itertuples(index=False):
        ws.append(list(r))
    for col, f in (fmts or {}).items():
        j = list(df.columns).index(col) + 1
        for row in ws.iter_rows(min_row=start + 1, max_row=start + len(df), min_col=j, max_col=j):
            row[0].number_format = f

k = S["kpis"]; c = S["concentration"]; r = S["retention_avg"]
book = Workbook(); ws = book.active; ws.title = "Summary"
rows = [
    ("Customer Analytics: Segmentation and Retention", None),
    ("Data: UCI Online Retail II, UK online gift retailer, Dec 2009 to 9 Dec 2011. Identified customers only.", None),
    ("", None),
    ("Key numbers", None),
    ("Customers", f"{int(k['customers']):,}"),
    ("Orders", f"{int(k['orders']):,}"),
    ("Revenue (identified customers)", f"£{k['revenue']:,.0f}"),
    ("Average order value", f"£{k['avg_order_value']:,.2f}"),
    ("Orders per customer", f"{k['orders_per_customer']:.2f}"),
    ("Top 1% / 10% / 20% of customers, share of revenue", f"{c['top_1pct_share']:.0%} / {c['top_10pct_share']:.0%} / {c['top_20pct_share']:.0%}"),
    ("Customers who ordered only once", f"{S['one_time_customers']:,} ({S['one_time_share']:.0%})"),
    ("New customers ordering again 1 / 3 / 6 / 12 months later (avg)", f"{r['1']:.0%} / {r['3']:.0%} / {r['6']:.0%} / {r['12']:.0%}"),
    ("At Risk + Cannot Lose Them (win-back target)", f"{S['winback_customers']:,} customers, £{S['winback_value']:,.0f} past spend"),
    ("United Kingdom share of revenue", f"{S['uk_revenue_share']:.0%}"),
    ("", None),
    ("Notes", None),
    ("Guest orders without a Customer ID", f"£{S['guest_revenue']:,.0f} ({S['guest_revenue']/S['total_revenue']:.0%} of all revenue), excluded"),
    ("Snapshot date for recency", "10 Dec 2011, the day after the last sale"),
    ("Partial month", "Dec 2011 has only 9 days and is excluded from trends and retention"),
    ("Retention averages", f"Cohorts {S['retention_cohorts']}; Dec 2009 left out because earlier purchases are unknown"),
]
for i, (a, b) in enumerate(rows, 1):
    ws.cell(row=i, column=1, value=a); ws.cell(row=i, column=2, value=b)
for cell in ("A1",): ws[cell].font = Font(bold=True, size=14)
for cell in ("A4", "A16"): ws[cell].font = Font(bold=True, size=12)
widths(ws, [58, 52]); ws.add_image(img(OUT / "chart_segments.png"), "D2")

ws = book.create_sheet("Segments")
s2 = seg.rename(columns={"segment": "Segment", "customers": "Customers", "revenue": "Revenue (GBP)",
                         "avg_recency_days": "Avg days since last order", "avg_orders": "Avg orders",
                         "avg_spend": "Avg spend (GBP)", "customer_share": "% of customers", "revenue_share": "% of revenue"})
table(ws, s2, fmts={"Revenue (GBP)": "£#,##0", "Avg days since last order": "0", "Avg orders": "0.0",
                    "Avg spend (GBP)": "£#,##0", "% of customers": "0%", "% of revenue": "0%"})
ws["A12"] = "Scores: recency, frequency and spend each ranked 1 to 5 in equal-sized groups. Segment rules are in sql/03_rfm.sql."
ws["A14"] = "What to do"; ws["A14"].font = Font(bold=True)
actions = [("Champions", "Keep them: early access to new ranges, account manager for the top 1%."),
           ("Loyal / Potential Loyalists", "Grow them: volume pricing, bundles of best sellers."),
           ("At Risk / Cannot Lose Them", "Win back: personal outreach, sorted by past spend (see Win-back list)."),
           ("Hibernating / Lost", "Low-cost email only; most were one or two small orders.")]
for i, (a, b) in enumerate(actions, 15):
    ws.cell(row=i, column=1, value=a).font = Font(bold=True); ws.cell(row=i, column=2, value=b)
widths(ws, [26, 12, 15, 16, 11, 14, 13, 12]); ws.row_dimensions[1].height = 32
ws.add_image(img(OUT / "chart_concentration.png"), "J2")

ws = book.create_sheet("Win-back List")
w2 = wb_list.rename(columns={"CustomerID": "Customer ID", "segment": "Segment", "recency_days": "Days since last order",
                             "frequency": "Orders", "monetary": "Past spend (GBP)"})
table(ws, w2, fmts={"Past spend (GBP)": "£#,##0"})
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:E{len(w2)+1}"; widths(ws, [12, 18, 20, 9, 16])

ws = book.create_sheet("Cohort Retention")
cols = [int(x) for x in coh.columns]
header(ws, 1, ["First-order month"] + [f"Month {x}" for x in cols])
for idx, row in coh.iterrows():
    ws.append([idx] + [None if pd.isna(v) else float(v) for v in row.values])
last_col = get_column_letter(len(cols) + 1)
for row in ws.iter_rows(min_row=2, min_col=2, max_col=len(cols) + 1):
    for x in row: x.number_format = "0%"
ws.conditional_formatting.add(f"C2:{last_col}{len(coh)+1}",
                              ColorScaleRule(start_type="num", start_value=0, start_color="EEF4FC",
                                             end_type="num", end_value=0.45, end_color="1C5CAB"))
ws.freeze_panes = "B2"; widths(ws, [16] + [8] * len(cols))
ws.cell(row=len(coh) + 3, column=1, value="Share of each month's new customers who ordered again N months later. Dec 2009 includes customers who bought before the data starts.")

ws = book.create_sheet("Monthly KPIs")
m2 = mo.rename(columns={"month": "Month", "revenue": "Revenue (GBP)", "orders": "Orders",
                        "active_customers": "Active customers", "new_customers": "New customers"})
table(ws, m2, fmts={"Revenue (GBP)": "£#,##0"}); widths(ws, [10, 15, 10, 16, 15])
ws.add_image(img(OUT / "chart_monthly.png"), "G2")

ws = book.create_sheet("Countries")
c2 = ctry.rename(columns={"customers": "Customers", "orders": "Orders", "revenue": "Revenue (GBP)", "avg_order_value": "Avg order (GBP)"})
table(ws, c2, fmts={"Revenue (GBP)": "£#,##0", "Avg order (GBP)": "£#,##0"}); widths(ws, [22, 11, 9, 15, 15])

ws = book.create_sheet("All Customers RFM")
a2 = rfm.rename(columns={"CustomerID": "Customer ID", "recency_days": "Days since last order", "frequency": "Orders",
                         "monetary": "Spend (GBP)", "r_score": "R", "f_score": "F", "m_score": "M", "segment": "Segment"})
table(ws, a2, fmts={"Spend (GBP)": "£#,##0"}); ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:H{len(a2)+1}"; widths(ws, [12, 20, 9, 13, 5, 5, 5, 20])

book.save(OUT / "Customer_Analytics.xlsx"); print("saved workbook")
