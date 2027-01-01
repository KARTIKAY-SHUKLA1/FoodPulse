# Talking through FoodPulse

## 60-second introduction

“I wanted to understand where a food delivery team should investigate lost orders. I found a licensed dataset of real monthly demand and used Python to reconcile 18,991 orders. It covers only the top 100 customers and has no event or delivery timestamps. I built a separate, seeded simulation to explore the rest of the customer journey. I loaded both into separate relational tables, ran 27 SQL analyses and checked 12 KPIs in Excel. The simulation shows why a single abandonment number can mislead. Of 1,977 checkouts without a delivery, 452 actually placed an order that was cancelled. I would investigate those through operations and instrument payment failures for the rest. I refreshed the four-page Power BI project and verified 35 measures. The project demonstrates how I would decide what to test. It doesn't estimate real business impact.”

## Walkthrough

Open the [architecture](../README.md), then show [SQL](../sql/analytics_queries.sql), the [notebook](../notebooks/FoodPulse.ipynb) and Overview in [Excel](../dashboards/excel/FoodPulse.xlsx). Explain that the source workbook repeats subtotals. Matching client totals after removing subtotal columns prevented double counting. Draw Campaigns → Sessions → Orders and Sessions → Events. Show why one spend value cannot be repeated for every event. Use the [formula guide](methods.md) for the denominator and the [brief](../reports/insights/brief.md) for recommendations.

## 25 interview questions

1. **Why this project after e-commerce segmentation?** It studies product steps, paid acquisition and delivery operations with session-level decisions.
2. **What is real?** Monthly counts by customer and restaurant in the Encalientes sample. The funnel, financial and operational details are simulated.
3. **Why separate the datasets?** No shared identity or time basis exists. Joining by arbitrary IDs would create false evidence.
4. **What is the observed grain?** One positive count for a customer, restaurant and month. A row can represent several orders.
5. **How did you clean the workbook?** I filled merged headers across columns, kept month labels, dropped blanks and checked customer and overall totals.
6. **Why use a seed?** It reproduces scenarios with the same code and libraries. It doesn't make assumed probabilities realistic.
7. **How does ETL handle reruns?** It checks the cached source hash, rebuilds frames and replaces table rows in a transaction, deleting children first.
8. **Which database did you test?** SQLite and isolated MySQL 8.0.45 through SQLAlchemy. All 27 queries matched across 3,848 rows. I increased session-level precision for ratios.
9. **Why use a CTE?** Funnel counts sessions per stage first. A second step uses LAG to retrieve the prior count without nesting windows.
10. **When would you use RANK instead of ROW_NUMBER?** RANK preserves ties for restaurant comparisons. ROW_NUMBER with an ID tie-breaker selects one favorite.
11. **How do you prevent invalid conversions?** Sort within session, reject duplicate times and require steps starting at one without gaps. Check delivery events against orders.
12. **What does 27.06% mean?** 6,495 delivered orders divided by 24,000 simulated searches. A session can produce at most one order.
13. **Why isn't cart loss one minus checkout over cart?** That measures just the next transition. My abandonment definition includes all later failures through delivery.
14. **Where would you experiment first?** Menu to cart loses 9,437 sessions. Randomize price visibility by buyer and monitor completed conversion and AOV.
15. **How is a new buyer defined?** The first completed session in start-time order. Prior history is unknown and overlapping sessions are a limitation.
16. **How do you attribute sales?** Each simulated session has one paid click. Its campaign receives the entire after-discount completed basket.
17. **How do CAC and CPO differ?** Both use media spend. CAC divides by first buyers and CPO by all completed orders.
18. **Why avoid ROI?** ROAS here divides attributed basket value by media spend. Platform margin, delivery costs and incremental returns are unavailable.
19. **Why can conversion rise while CAC worsens?** Clicks may cost more or more purchases may come from existing buyers.
20. **What is gross order value?** Completed baskets before discounts. Divide by deliveries to get AOV. It cannot establish platform income.
21. **What is your delay rule?** Over 45 minutes from placement to delivery. The dataset has no promised deadline, so this is a threshold.
22. **How would you diagnose delays?** Compare zone and hour together, then collect ready and pickup times to separate kitchen and courier delays.
23. **What Power BI issue matters most?** Campaign spend is monthly. A day filter can shrink purchases while leaving spend unchanged. I restrict the growth page to campaign-level slicers.
24. **Why DAX DIVIDE?** It evaluates totals under current filters and returns blank for zero denominators. Averaging channel ratios would weight channels incorrectly.
25. **What bug did you find?** Simulated completion initially followed checkout by a fixed minute. I tied it to the delivery timestamp and added a regression test.
