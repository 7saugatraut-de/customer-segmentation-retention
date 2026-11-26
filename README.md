# Customer Analytics: Segmentation and Retention

Who are an online retailer's most valuable customers, how many come back after their first order, and which high-value customers are slipping away? SQL, Python and Excel on about 1 million real sales lines.

![Share of customers and revenue by segment](images/chart_segments.png)

| Headline | Value |
|---|---|
| Revenue from the top 10% of customers | **63%** (top 1% = 31%) |
| Champions segment | **25%** of customers, **70%** of revenue |
| Customers who ordered only once | **1,621** (28%) |
| New customers ordering again the next month | **21%** on average |
| At Risk and Cannot Lose Them customers | **829** customers, **£1.49M** past spend |
| United Kingdom share of revenue | **83%** |

## Data
[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii): sales from a UK online gift retailer, 1 Dec 2009 to 9 Dec 2011 (CC BY 4.0). Not stored here; see [data/README.md](data/README.md).

After cleaning: 1,001,883 sales lines. Of these, 5,851 identified customers placed 36,471 orders worth £16.7M. Guest orders without a customer ID (£2.6M, 13% of revenue) are excluded from customer analysis.

## Method
1. **Build the database** (`src/00_build_db.py`): removes duplicates, cancelled orders and the original orders they cancelled, zero or negative quantities and prices, and non-product lines such as postage and fees. Loads the result into SQLite.
2. **SQL analysis** (`sql/`):
   - `01_kpis.sql`: customers, orders, revenue, average order value
   - `02_monthly.sql`: monthly revenue, active and first-time customers
   - `03_rfm.sql`: Recency, Frequency and Monetary scores (1 to 5, by quintile with `NTILE`) and 9 segments
   - `04_cohorts.sql`: monthly cohorts by first-order month and how many return in later months
   - `05_countries.sql`: revenue and customers by country
3. **Summary tables, charts, workbook and one-pager** (`src/01_analysis.py` to `src/04_onepager.py`).
4. **Verification** (`src/verify.py`): recomputes the KPIs, concentration, recency, frequency, segment coverage, win-back value and a cohort value with pandas only, independently of the SQL.

## Findings and recommendations
- **Protect the Champions.** 25% of customers bring 70% of revenue, and the top 1% alone bring 31%.
- **Win the second order.** 28% of customers ordered only once, and about 79% of new customers do not return the next month. A follow-up offer after the first purchase is the clearest growth lever.
- **Win back lapsed high-value customers.** 829 customers in the At Risk and Cannot Lose Them groups last ordered about a year ago and spent £1.49M in total. The workbook ranks them by past spend.
- **Reduce dependence on one market.** The United Kingdom is 83% of revenue.

| Segment | Customers | % of customers | % of revenue |
|---|---|---|---|
| Champions | 1,463 | 25% | 70% |
| Loyal | 518 | 9% | 10% |
| Potential Loyalists | 710 | 12% | 4% |
| New | 167 | 3% | 0.3% |
| Need Attention | 652 | 11% | 3% |
| At Risk | 812 | 14% | 8% |
| Cannot Lose Them | 17 | 0.3% | 0.5% |
| Hibernating | 616 | 11% | 2% |
| Lost | 896 | 15% | 2% |

![Cohort retention](images/chart_cohorts.png)

## Deliverables
- [Excel workbook](reports/Customer_Analytics.xlsx): summary, segments with actions, ranked win-back list, cohort retention heat map, monthly KPIs, countries and every customer's RFM score
- [One-page summary (PDF)](reports/Customer_Analytics_Summary.pdf)
- Charts in [images/](images) and result tables in [results/](results)

## Limits
- Guest orders (13% of revenue) have no customer ID and are excluded.
- The data ends 9 Dec 2011, so December 2011 is left out of trends and retention.
- Customers first seen in December 2009 may have bought before the data starts, so that cohort is shown but left out of retention averages.
- RFM quintiles split customers with equal values arbitrarily at the cut points.

## Run it
```
pip install -r requirements.txt
python src/00_build_db.py
python src/01_analysis.py
python src/02_charts.py
python src/03_workbook.py
python src/04_onepager.py
python src/verify.py
```
The SQL files can also be run directly in any SQLite tool, such as DB Browser for SQLite.

## Project structure
```
data/        download instructions (data and database not included)
sql/         the five SQL queries
src/         database build, analysis, charts, workbook, summary and verification scripts
reports/     Excel workbook and one-page PDF
results/     result tables (CSV, JSON)
images/      charts
```

**Author:** Saugat Raut ([LinkedIn](https://www.linkedin.com/in/saugatraut/)) · Related project: [Inventory Replenishment Optimization](https://github.com/7saugatraut-de/inventory-replenishment-optimization)
