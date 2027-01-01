# FoodPulse | Decision brief

## Observed demand • Encalientes, January 2019 through June 2021

The selected 100 customers account for 18,991 orders across 642 restaurants. Restaurant 27174 leads with 795 orders from 62 customers, or 4.19% of sampled volume. Its reach makes it a candidate for a partner review. Compare its share and unique buyer reach in a representative sample before committing promotional support. This file cannot establish platform market share, service quality or financial performance.

![Selected demand](../figures/observed.png)

Source and transformation credit in [methods](../../docs/methods.md).

## Simulation • Q1 2025, INR

**Prioritize the menu experiment.** Of 24,000 search sessions, 20,677 reach a menu, 11,240 add to cart, 8,472 start checkout and 6,495 finish with a delivery. Menu to cart loses 9,437 sessions (45.64%). This is the largest addressable group by count. A price transparency hypothesis is testable with randomized menu variants. Monitor menu-to-cart conversion, final conversion and gross AOV.

![Session counts](../figures/funnel.png)

**Separate checkout friction from cancellations.** Cart abandonment reaches 42.22% and checkout abandonment 23.34%. Of 1,977 failed checkouts, 1,525 have no order and 452 have a cancellation. Add payment error instrumentation and cancellation reason codes. Monitor placement per checkout and cancellations per placement separately.

**Compare incremental acquisition costs.** Paid Search converts 32.01% of clicks versus Affiliate's 26.94%, yet costs ₹69.29 per first buyer versus ₹56.36. Affiliate ROAS is 13.87× against Paid Search's 10.99×. Pilot a capped affiliate budget increase with a holdout and track incremental CAC, repeat rate and marginal net basket value per rupee. Simulated media prices drive these differences.

**Check saturation before scaling spend.** First buyers fall from 1,968 in January to 1,072 in March while spend stays near ₹93k per month. The fixed buyer pool mechanically reduces acquisition headroom. Test separate prospecting and returning campaigns. Monitor first buyers, CAC and returning orders. Across nine campaigns, ₹271,268 buys 24,000 clicks from 905,207 modeled impressions. Net basket value of ₹3,336,663 implies 12.30× attributed ROAS and CAC of ₹62.61 across 4,333 first buyers.

**Measure coupon incrementality.** 2,645 of 6,495 deliveries use a discount, totaling ₹131,960. Mean gross baskets of ₹535.14 without discounts and ₹543.91 with ₹80 off do not establish a lift. Offer assignment in the generator cannot affect placement. Randomize offers before checkout in a future study and track redemption, net basket per eligible session and contribution after funding costs.

**Review dispatch by hour and zone.** Of 6,947 placements, 93.49% complete. Completed gross value is ₹3,468,623 and AOV is ₹534.05. Mean delivery takes 36.05 minutes, median 36 and 17.54% exceed 45. West exceeds the threshold on 27.58% of deliveries versus Central's 12.35%. At 13:00 volume peaks at 1,100 orders with 8.36% cancellations versus 3.58% at noon. Pilot extra dispatch coverage in matched time blocks. Monitor delay share, cancellation rate and courier cost per completion.

**Inspect restaurant handoffs.** Restaurant 3 averages 44.66 minutes versus 36.05 overall. Record acceptance, ready and pickup times to separate preparation from travel. Compare median ready-to-pickup delay and completion across matched zones. The generator explicitly increases durations for restaurants 1–4.

All proposed interventions are hypotheses. No improvement, profit or causal effect was measured.
