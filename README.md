# FoodPulse — Food Delivery & Product Growth Analytics

**Where should a delivery team investigate lost orders?** This portfolio project separates demand, product friction, acquisition costs and delivery failures. The observed sample supports restaurant demand analysis. A separate simulation lets the analyst follow one paid click through to delivery.

[Decision brief](reports/insights/brief.md) · [Excel workbook](dashboards/excel/FoodPulse.xlsx) · [Executed notebook](notebooks/FoodPulse.ipynb) · [27 SQL queries](sql/analytics_queries.sql) · [Native Power BI project](dashboards/powerbi/README.md)

**Stack** · Python, Pandas, NumPy, SQLAlchemy, MySQL 8, SQLite, SQL, Jupyter, Matplotlib, Seaborn, Power BI, DAX, Excel and Pytest.

## Power BI Dashboard Preview

These four pages come from the exported Power BI report. Only the bottom chart on the executive page uses **observed data** from Encalientes. All other visuals use **simulated Q1 2025 data**.

### Executive Business Overview

The top cards and charts show simulated order value, completion and demand by zone. The separate monthly trend covers 18,991 observed orders from 100 selected customers in Mexico.

![Executive Business Overview — simulated KPIs and observed monthly demand](docs/screenshots/executive-business-overview.png)

### Product and Conversion Analytics

Of 24,000 simulated searches, 6,495 led to delivery. The largest drop came between menu view and cart, where 9,437 sessions ended.

![Product and Conversion Analytics — simulated session funnel and drop-offs](docs/screenshots/product-and-conversion-analytics.png)

### Growth and Campaign Analytics

The nine simulated campaigns generated 4,333 first purchases at ₹62.61 per new buyer. The monthly chart uses the same color for both series. In March, 1,072 first orders and 1,100 repeat orders accounted for 2,172 deliveries.

![Growth and Campaign Analytics — simulated campaign costs and returns](docs/screenshots/growth-and-campaign-analytics.png)

### Delivery and Operations Analytics

The simulated median delivery took 36 minutes. West had the highest share of deliveries over 45 minutes, and the restaurant table highlights where to investigate delays.

![Delivery and Operations Analytics — simulated delivery times and cancellations](docs/screenshots/delivery-and-operations-analytics.png)

## Evidence

|Scope|Result|Decision|
|---|---|---|
|Observed • Mexico, Jan 2019–Jun 2021|18,991 orders from 100 selected customers across 642 restaurants. Partner 27174 reached 62 buyers.|Validate reach beyond the top-customer sample before selecting partners.|
|Simulated • Q1 2025|24,000 searches → 20,677 menus → 11,240 carts → 8,472 checkouts → 6,495 deliveries.|Test menu price clarity. Of 1,977 checkout losses, 452 were cancellations.|
|Simulated • paid acquisition|₹271,268 spend, 4,333 first buyers, ₹62.61 CAC and 12.30× attributed ROAS.|Test affiliate expansion with a holdout before shifting spend.|
|Simulated • operations|6,947 placements, 6.51% cancelled, 36-minute median delivery and 17.54% above 45 minutes.|Review West coverage and peak-hour staffing.|

### Analytical previews from Python

![Observed monthly orders](reports/figures/observed.png)
![Simulated funnel](reports/figures/funnel.png)

The Excel workbook includes a native PivotTable, structured tables, filtered detail, three charts and 12 reconciled formula KPIs. The [native PBIP](dashboards/powerbi/project/FoodPulse.pbip) contains four pages and 40 visual containers. Desktop refreshed five tables and all 35 DAX measures matched reference checks. The previews show the exported report with filters set to All. Interactive slicer behavior remains untested.

## Data and architecture

[Encalientes order matrix](https://data.mendeley.com/datasets/2h5v92w5hm/1), Sanchez et al. (2023), Mendeley Data V1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reshaped into 12,832 nonempty customer–restaurant–month counts and aggregated for analysis. The sample represents the top 100 customers of Encalientes in Aguascalientes, Mexico. No matching event logs, campaign spend, order prices or delivery timestamps were available. All session and order details come from NumPy seed 4141. The two populations share no keys.

~~~mermaid
flowchart LR
    A[Mendeley XLSX] --> B[Checksum and subtotal reconciliation]
    B --> C[Observed monthly demand]
    D[Seeded scenario] --> E[Campaigns]
    E --> F[Sessions]
    F --> G[Events]
    F --> H[Orders]
    C --> I[SQLAlchemy load]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J[SQLite or configured MySQL]
    J --> K[27 SQL extracts]
    K --> L[Excel and notebook]
    I --> M[CSV inputs for Power BI]
~~~

The [schema](sql/schema.sql) keys observed counts by customer, restaurant and month. Campaigns have many sessions. Each session has one to five events and at most one order. The journey view preserves sessions with no order. Spend is joined **after** grouping purchases by campaign to avoid multiplying costs.

~~~sql
-- Which simulated sessions lead to a delivery?
SELECT channel, COUNT(*) AS searches, SUM(purchase) AS deliveries,
       AVG(1.0 * purchase) AS conversion
FROM sessions
GROUP BY channel;
~~~

RealTrend uses LAG for monthly change. Funnel uses sequential CTEs for stage losses. Ads_channel sums campaign numerators before calculating ratios. See the [query guide and KPI dictionary](docs/methods.md).

**Simulated KPIs.** Completed gross baskets total ₹3,468,623 before ₹131,960 discounts. AOV is gross divided by deliveries. Completion divides deliveries by placements. Repeat rate is 37.09% of purchasing customers. CAC divides spend by first buyers. ROAS divides attributed after-discount basket value by spend. These values cannot establish platform revenue, profit, causal effects or promised-time compliance.

## Quality and verification

- **ETL** checks the source SHA-256, excludes subtotal columns, reconciles customer totals and rejects duplicate keys. In the simulation it checks event order, cancellation status and delivery timestamps.
- **Exploratory analysis** covers order trends, basket sizes, restaurant demand, delivery times, cancellations and channel performance in the executed notebook.
- **11 tests passed** on Windows. Python, SQL and Excel agreed on 12 summary KPIs. MySQL and SQLite returned matching results for all 27 queries. [Validation record](docs/validation.md)

## Run on Windows PowerShell

Use 64-bit Python 3.14 (tested on 3.14.2). Close the workbook first. Initial setup and first data download require internet access.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe pipeline.py
.\.venv\Scripts\python.exe -m pytest -q
~~~

The third command runs the entire refresh. Pandas and NumPy prepare the inputs, SQLAlchemy loads SQLite by default, XlsxWriter builds Excel, OpenPyXL reads back results, and Jupyter executes Matplotlib and Seaborn EDA. With Windows Excel registered, the refresh uses local Excel automation for recalculation and a PivotTable. Set `$env:NATIVE_EXCEL="0"` before running to use cached formulas without a PivotTable. The pipeline replaces generated files. Keep custom edits separately.

**MySQL 8 option.** Create an empty dedicated foodpulse database and a user with table, index, view and data privileges there. Copy .env.example to .env and set DATABASE_URL to the commented PyMySQL pattern with URL-encoded credentials. Run the same command. The loader replaces rows in its five tables and recreates the journey view, so use only a dedicated database. For isolated verification with MySQL Server 8.0 under Program Files, run `.\.venv\Scripts\python.exe verify_mysql.py` after the pipeline. MySQL 8.0.45 matched all 27 SQLite queries across 3,848 rows without changing the installed service. Remove the override to restore SQLite.

## Repository map

|Path|Purpose|
|---|---|
|src/ and pipeline.py|Fetch, validation, simulation, database, reconciliation, Excel and EDA|
|data/raw, data/processed, data/synthetic|Generated cache, named query results plus observed input, independent scenario inputs. Excluded from Git.|
|sql/ and tests/|DDL, analytical SQL and Pytest checks|
|notebooks/ and reports/|Executed analysis, seven figures, [quality audit](reports/quality.csv) and recommendations|
|dashboards/|Excel and native PBIP. Run `.\.venv\Scripts\python.exe build_bi.py --local` after ETL, open dashboards/powerbi/local/FoodPulse.pbip and refresh.|
|docs/|[Methods](docs/methods.md), [résumé variants](docs/resume.md), [interview guide](docs/interview.md) and [validation record](docs/validation.md)|

The sample overrepresents frequent users. Simulated behavior reflects explicit rules, including a fixed pool of potential buyers. The brief is a reviewed snapshot for the supplied seed. Reassess it after changing assumptions. Original code uses the [MIT license](LICENSE).

## Author

Owned and maintained by [Kartikay Shukla](https://github.com/KARTIKAY-SHUKLA1).
