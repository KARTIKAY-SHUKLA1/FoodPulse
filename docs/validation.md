# Delivery and validation record

Run environment • Windows PowerShell, Python 3.14.2, SQLite and native desktop Excel. See [README](../README.md) for installation and exact execution commands.

- Download matched the Mendeley hash. 12,832 observed cells reconciled to 18,991 orders, 642 restaurants, 100 customers and 30 months. [Attribution and assumptions](methods.md).
- Simulation generated 9 campaigns, 905,207 impressions, 24,000 clicks and sessions, 70,884 events, 6,947 placements, 6,495 deliveries and 452 cancellations. No duplicate rows. Missing delivery timestamps, durations and delay indicators correspond to cancellations.
- All 27 SQLite queries returned results. The ETL test loaded a fresh SQLite file twice. Python, SQL and Excel matched on 12 summary measures. Additional checks compared stage counts and delivery metrics.
- Excel desktop recalculated the workbook. OpenPyXL inspection found 14 sheets, 11 tables, three charts and a native PivotTable. All five notebook code cells executed and seven PNGs were saved.
- Pytest passed 11 tests. One third-party anyio deprecation warning appeared. Windows Jupyter issued local kernel transport and event loop warnings. pip check found no broken requirements. The build environment inherited system packages. A clean-machine install was not tested.
- [Full results and recommended experiments](../reports/insights/brief.md) • [Role-specific bullets](resume.md) • [Interview preparation](interview.md).
- [MySQL 8.0.45 verification](../verify_mysql.py) used a random loopback port and ephemeral credentials. Five tables, primary keys, three foreign keys, the journey view and row counts passed checks. All 27 queries matched SQLite across 3,848 rows after sorting with numeric tolerance 1e-7. Division precision is raised for the query session only. The same Python and Excel checks passed. The disposable server was shut down and removed.
- [Power BI Desktop](../dashboards/powerbi/README.md) opened the local PBIP and refreshed five import partitions to Ready. [DAX checks](../verify_bi.ps1) matched 31 summary measures and four stage measures, five stages, nine campaigns, three channels, three months and three zones. Observed volume stayed at 18,991 under campaign filters. There were 1,607 simulated returning buyers across 2,162 repeat orders.
- The four pages and 40 visual containers were checked structurally. Desktop control permission was unavailable for export. Rendered layout, slicer clicks, PBIX saving and PDF export remain unverified. No screenshots are claimed.
- Final Pytest rerun passed all 11 cases.

## Local history

Run `git log --reverse --oneline` to include the documentation commit and any subsequent work.

|Commit|Milestone|
|---|---|
|d223c47|Environment and configuration|
|b1a89f1|Verified source and subtotal reconciliation|
|4f6cb9f|Simulation and validation|
|cc41481|Relational load and audit|
|0a791f6|27 business queries|
|304adf5|Executed notebook and charts|
|975f985|Excel and PivotTable|
|ed5b8ec|Power BI build materials|
|8049cd0|Integrated pipeline, timing correction, tests and findings|
|62971f0|Portfolio documentation|
|97d5806|Isolated MySQL verification|
|73705e4|Native Power BI and DAX verification|
