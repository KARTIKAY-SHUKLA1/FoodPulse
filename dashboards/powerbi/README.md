# Build in Desktop

This is a report kit. No PBIX was built or tested. Run the pipeline first.

1. Open a blank report, Transform data > Manage parameters > New. Create text parameter Root containing the absolute project folder without a trailing slash. Create a Blank Query named ReadTable. Replace its Advanced Editor contents with ReadTable.pq.
2. Create five blank queries with these names and formula bar expressions. Close and apply.

|Name|Expression|
|---|---|
|Observed|= ReadTable("processed","observed")|
|Campaigns|= ReadTable("synthetic","campaigns")|
|Sessions|= ReadTable("synthetic","sessions")|
|Orders|= ReadTable("synthetic","orders")|
|Events|= ReadTable("synthetic","events")|

3. Remove auto relationships. Model view > Manage relationships. Use single direction from Campaigns[campaign] (1) to Sessions[campaign] (*), Sessions[sid] (1) to Events[sid] (*) and Sessions[sid] (1) to Orders[sid] (*). Force one-to-many even with one order per session. Leave Observed disconnected. Hide numeric identifiers from sums. Sort Events[stage] by Events[step]. Keep month as ISO text.
4. Modeling > New measure, paste each line of Measures.dax separately in order. Format rates, losses, conversion, usage, shares, CTR and completion as percentages with two decimals. Use INR for monetary measures, decimal x for ROAS. View > Themes > Browse > theme.json.
5. Use 1280 × 720 pages with 28 px margins, 16 px gaps, 48 px navy title strip, 92 px KPI row and two equal chart columns above a bottom detail matrix. Use 24 pt titles and 12 pt labels. Mark every simulated section in its heading. Use orange for losses and teal for completed volume. Include counts in rate tooltips.

|Page|Cards|Left and right charts|Bottom detail and filters|
|---|---|---|---|
|01 Executive • simulation with separate observed panel|Gross INR, Placed Orders, AOV, Completion Rate|Gross INR by Sessions day line and by Orders zone bar|Orange-bordered **Observed • selected customers only** line of Observed Orders by Observed month, tooltip Observed Buyers. Campaigns month filters simulated visuals only.|
|02 Product • simulation|Conversion, Cart Loss, Checkout Loss|Funnel of Reached by Events stage and bar of Conversion by Campaigns channel|Stage matrix with Reached, Lost Sessions, Drop Rate. Slice Sessions segment and Campaigns month.|
|03 Growth • simulation|Spend INR, First Buyers, CAC, ROAS|Cluster First Buyers and Repeat Orders by Campaigns month as order mix. Scatter CAC vs ROAS by campaign sized by spend.|Campaign matrix with CTR, Click Conversion, Net Basket, CPO, Discount Usage, Returning Buyers. Filter only Campaigns month and channel to preserve spend grain.|
|04 Operations • simulation|Mean Minutes, Median Minutes, Late Share, Cancellation Rate|Placed Orders by hour_of_day sorted ascending and Late Share by zone|Rows rid, values Placed Orders, Completion Rate, Mean Minutes, Late Share. Highlight high delays. Slice zone and Campaigns month.|

Keep filters page-local. Use Edit interactions to isolate observed visuals. Buyers can appear as both first and returning within a period. Check unfiltered totals against reports/insights/brief.md and data/processed/Summary.csv. Confirm stage losses sum to 17,505, then save locally as FoodPulse.pbix. Refresh after rerunning ETL.
