# Measurement contract

## Source and permissions

Sanchez, Claudia, Julieta Dominguez-Soberanes, Alejandra Arreola and Samantha Licea (2023). [Dataset of Number of Orders of Clients and Restaurants from a Delivery Food Application](https://data.mendeley.com/datasets/2h5v92w5hm/1), Mendeley Data V1, DOI 10.17632/2h5v92w5hm.1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include reshaping, omission of blanks and totals, aggregation and visualization. The source covers top customers of Encalientes, Aguascalientes, Mexico. The project license applies to original code.

The downloader checks the publisher SHA-256 before caching. Two header rows encode restaurant and month. Forward-fill merged restaurant headings, select ISO month columns, omit grand totals and treat blank counts as no sales. Retain positive cells only. Reject duplicate keys, fractional counts and differences from per-client or grand totals. No interpolation. Customer and partner numbers identify sample entities only. No licensed matching event, ad, price or fulfillment file was identified. Joining unrelated logs would invent relationships.

## Independent scenario

NumPy default_rng seed 4141 creates 24,000 paid sessions sorted by local naive time over 90 days. Draw 7,500 possible buyer IDs with replacement. Lunch and evening hours are overweighted. Channel probabilities are 45% Social, 35% Paid Search and 20% Affiliate. One click starts one session and one campaign is one month-channel pair. Impressions are rounded clicks divided by scenario CTR (1.8%, 5.4%, 3.2% respectively). Spend uses ₹9, ₹15 and ₹10 per click. Attribute 100% of each completed net basket to that session's click. No organic traffic, assisted credit or cross-device stitching.

Each session follows a single prefix with no retries. Search to menu probability is 86%. Menu to cart probabilities are 46%, 64% and 56% in channel order. Cart to checkout is 76%, then placement 82%. Steps 1–4 occur one minute apart. Placement coincides with checkout for those placing orders. Step 5 occurs on delivery. New means no earlier completed session by session start order. Overlapping sessions are classified retrospectively. The first purchase in this window counts as acquisition, with no pre-window history.

Simulated zones and restaurants are independent draws. Cancellation probability is 4% plus 4 points at hours 13, 19 and 20 and 5 points for restaurants 1–4. Duration is rounded normal with mean 29 and SD 8 minutes plus 9 at peak, 6 in West and 8 for restaurants 1–4, minimum 8. Missing delivery timestamps, minutes and delay flags are expected only for cancellations. There is no promise timestamp. Amount is an integer ₹180–900. Discounts ₹0/40/80 have probabilities 60/30/10% and are zeroed on cancellation. Time reporting uses session date, placement hour and elapsed delivery minutes.

## Metrics

|Metric|Calculation|
|---|---|
|Observed volume and reach|Sum positive cell counts and distinct customers with orders. Growth = current volume / prior month volume − 1.|
|Placed, completed, cancelled|Count order rows, non-null delivery durations and remaining orders respectively. Completion and cancellation divide by placed. Simulated monthly growth uses placements, unadjusted for month length.|
|Gross order value, discounts, net basket|Sum pre-discount amounts on completions, sum redeemed amounts, then subtract discounts. Gross is a basket GMV proxy. No fees, revenue recognition, taxes, margins or ROI.|
|AOV, utilization|Gross / completed, discounted completions / completed.|
|Unique buyers, repeat rate|Distinct buyers with ≥1 completion, buyers with ≥2 / buyers with ≥1. Returning orders = completions less first purchases.|
|Duration, delay|Delivered minus placed in minutes. Mean, median and share strictly over 45 among completions only.|
|Stage conversion and loss|Unique sessions at step / previous step. Lost = previous less current. Loss % = lost / previous. First step has no prior. Overall = completed / searches.|
|Abandonment|1 − completed / reached cart or checkout respectively. Includes cancellations.|
|CTR, click conversion|Clicks / impressions, completed / clicks. Aggregate numerators and denominators before division.|
|Media CAC, CPO, ROAS|Spend / first buyers, spend / completions, attributed net baskets / spend. Exclude discounts from media costs. Undefined ratios should remain blank.|

## SQL guide

Each named statement exports its own CSV. Only Real-prefixed results use the public source.

|Statement|Decision supported|
|---|---|
|RealTrend|Compare month changes and cumulative demand.|
|RealPartners|Rank partners and check customer reach.|
|RealLoyalty|Identify customers ordering broadly versus frequently.|
|RealFavorites|Find each customer's leading restaurant, breaking ties by ID.|
|RealGaps|Locate gaps between active months with LEAD.|
|Summary|Set the operating baseline.|
|RepeatBuyers|Quantify multiple purchases within the window.|
|Daily|Plan daily capacity.|
|Monthly|Compare placement growth with completed value.|
|Funnel|Identify the largest step loss with LAG.|
|Abandonment|Compare cart and checkout leakage.|
|Acquisition|Track first purchases and cumulative reach.|
|Offers|Compare basket sizes by redeemed amount.|
|DelayBands|Size the long delivery tail.|
|SlowPartners|Screen restaurants above the overall mean.|
|Median|Find central durations with row numbers for odd or even samples.|
|CheckoutLoss|Separate unplaced sessions from cancellations by channel.|
|Restaurants|Prioritize partner reviews by workload and delays.|
|Hours|Plan staffing by placement hour.|
|Zones|Compare geographic demand and completion.|
|Dispatch|Locate high-load zone and hour pairs.|
|By_channel|Compare each stage across paid sources.|
|By_segment|Contrast first-time and returning journeys.|
|By_month|Check changes in funnel counts and conversion.|
|Ads_campaign|Review individual campaign economics.|
|Ads_channel|Allocate test budgets across channels.|
|Ads_month|Track acquisition efficiency over time.|
