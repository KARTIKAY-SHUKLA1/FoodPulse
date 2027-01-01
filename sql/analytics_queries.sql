-- RealTrend | Observed
WITH m AS (SELECT month,SUM(orders) volume FROM observed GROUP BY month)
SELECT m.*,1.0*volume/LAG(volume) OVER(ORDER BY month)-1 growth,
SUM(volume) OVER(ORDER BY month) cumulative FROM m ORDER BY month;

-- RealPartners | Observed
SELECT restaurant,SUM(orders) volume,COUNT(DISTINCT customer) buyers,
RANK() OVER(ORDER BY SUM(orders) DESC) position_rank FROM observed GROUP BY restaurant ORDER BY volume DESC,restaurant;

-- RealLoyalty | Observed
SELECT customer,SUM(orders) volume,COUNT(DISTINCT restaurant) breadth,COUNT(DISTINCT month) active_months FROM observed GROUP BY customer ORDER BY volume DESC;

-- RealFavorites | Observed
WITH r AS (SELECT customer,restaurant,SUM(orders) volume,
ROW_NUMBER() OVER(PARTITION BY customer ORDER BY SUM(orders) DESC,restaurant) priority FROM observed GROUP BY customer,restaurant)
SELECT * FROM r WHERE priority=1;

-- RealGaps | Observed
WITH m AS (SELECT DISTINCT customer,month FROM observed)
SELECT *,LEAD(month) OVER(PARTITION BY customer ORDER BY month) next_active FROM m;

-- Summary | Simulated
SELECT COUNT(*) placed,COUNT(minutes) completed,SUM(gross) gross,SUM(discount) discounts,
1.0*SUM(gross)/COUNT(minutes) aov,AVG(CASE WHEN status='cancelled' THEN 1.0 ELSE 0 END) cancellation,
AVG(minutes) mean_minutes,AVG(late) delay_rate FROM orders;

-- RepeatBuyers | Simulated
SELECT COUNT(*) buyers,AVG(CASE WHEN purchases>1 THEN 1.0 ELSE 0 END) repeat_rate
FROM (SELECT buyer,SUM(purchase) purchases FROM sessions GROUP BY buyer HAVING SUM(purchase)>0) b;

-- Daily | Simulated
SELECT day,COUNT(status) placed,SUM(purchase) completed,SUM(gross) gross FROM journey GROUP BY day ORDER BY day;

-- Monthly | Simulated
SELECT month,COUNT(status) placed,SUM(purchase) completed,SUM(gross) gross,
1.0*COUNT(status)/LAG(COUNT(status)) OVER(ORDER BY month)-1 growth FROM journey GROUP BY month ORDER BY month;

-- Funnel | Simulated
WITH f AS (SELECT step,stage,COUNT(*) reached FROM events GROUP BY step,stage),
p AS (SELECT f.*,LAG(reached) OVER(ORDER BY step) prior_count FROM f)
SELECT stage,reached,1.0*reached/prior_count conversion,prior_count-reached lost,
1-1.0*reached/prior_count loss_rate FROM p ORDER BY prior_count IS NOT NULL,step;

-- Abandonment | Simulated
SELECT 1-1.0*SUM(purchase)/SUM(CASE WHEN depth>=3 THEN 1 ELSE 0 END) cart,
1-1.0*SUM(purchase)/SUM(CASE WHEN depth>=4 THEN 1 ELSE 0 END) checkout,AVG(1.0*purchase) overall FROM sessions;

-- Acquisition | Simulated
SELECT day,SUM(acquired) first_buyers,SUM(SUM(acquired)) OVER(ORDER BY day) cumulative FROM sessions GROUP BY day ORDER BY day;

-- Offers | Simulated
SELECT discount,COUNT(*) completed,AVG(gross) basket,AVG(net) after_discount FROM orders WHERE status='completed' GROUP BY discount;

-- DelayBands | Simulated
SELECT CASE WHEN minutes<=30 THEN 'Fast' WHEN minutes<=45 THEN 'Standard' ELSE 'Slow' END speed,COUNT(*) volume FROM orders WHERE minutes IS NOT NULL GROUP BY speed;

-- SlowPartners | Simulated
SELECT rid,AVG(minutes) mean_minutes FROM orders GROUP BY rid HAVING AVG(minutes)>(SELECT AVG(minutes) FROM orders) ORDER BY mean_minutes DESC;

-- Median | Simulated
WITH d AS (SELECT minutes,ROW_NUMBER() OVER(ORDER BY minutes) seq,COUNT(*) OVER() n FROM orders WHERE minutes IS NOT NULL)
SELECT AVG(minutes) median_minutes FROM d WHERE 2*seq BETWEEN n AND n+2;

-- CheckoutLoss | Simulated
SELECT channel,SUM(CASE WHEN status IS NULL THEN 1 ELSE 0 END) unplaced,
SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END) cancelled FROM journey WHERE depth=4 GROUP BY channel;

-- Restaurants | Simulated
SELECT rid,COUNT(*) placed,COUNT(minutes) completed,1-1.0*COUNT(minutes)/COUNT(*) cancellation,
AVG(minutes) mean_minutes,AVG(late) delay_rate,SUM(gross) gross FROM orders GROUP BY rid ORDER BY placed DESC,rid;

-- Hours | Simulated
SELECT hour_of_day,COUNT(*) placed,COUNT(minutes) completed,1-1.0*COUNT(minutes)/COUNT(*) cancellation,
AVG(minutes) mean_minutes,AVG(late) delay_rate,SUM(gross) gross FROM orders GROUP BY hour_of_day ORDER BY placed DESC,hour_of_day;

-- Zones | Simulated
SELECT zone,COUNT(*) placed,COUNT(minutes) completed,1-1.0*COUNT(minutes)/COUNT(*) cancellation,
AVG(minutes) mean_minutes,AVG(late) delay_rate,SUM(gross) gross FROM orders GROUP BY zone ORDER BY placed DESC,zone;

-- Dispatch | Simulated
SELECT zone,hour_of_day,COUNT(*) placed,COUNT(minutes) completed,1-1.0*COUNT(minutes)/COUNT(*) cancellation,
AVG(minutes) mean_minutes,AVG(late) delay_rate,SUM(gross) gross FROM orders GROUP BY zone,hour_of_day ORDER BY placed DESC,zone,hour_of_day;

-- By_channel | Simulated
SELECT channel,COUNT(*) searches,SUM(CASE WHEN depth>=2 THEN 1 ELSE 0 END) menu,
SUM(CASE WHEN depth>=3 THEN 1 ELSE 0 END) cart,SUM(CASE WHEN depth>=4 THEN 1 ELSE 0 END) checkout,
SUM(purchase) completed,AVG(1.0*purchase) conversion FROM sessions GROUP BY channel ORDER BY channel;

-- By_segment | Simulated
SELECT segment,COUNT(*) searches,SUM(CASE WHEN depth>=2 THEN 1 ELSE 0 END) menu,
SUM(CASE WHEN depth>=3 THEN 1 ELSE 0 END) cart,SUM(CASE WHEN depth>=4 THEN 1 ELSE 0 END) checkout,
SUM(purchase) completed,AVG(1.0*purchase) conversion FROM sessions GROUP BY segment ORDER BY segment;

-- By_month | Simulated
SELECT month,COUNT(*) searches,SUM(CASE WHEN depth>=2 THEN 1 ELSE 0 END) menu,
SUM(CASE WHEN depth>=3 THEN 1 ELSE 0 END) cart,SUM(CASE WHEN depth>=4 THEN 1 ELSE 0 END) checkout,
SUM(purchase) completed,AVG(1.0*purchase) conversion FROM sessions GROUP BY month ORDER BY month;

-- Ads_campaign | Simulated
WITH a AS (SELECT campaign,SUM(acquired) buyers,SUM(purchase) purchases,SUM(net) attributed,
SUM(CASE WHEN discount>0 THEN 1 ELSE 0 END) redeemed FROM journey GROUP BY campaign)
SELECT c.campaign,SUM(impressions) impressions,SUM(clicks) clicks,SUM(spend) spend,SUM(buyers) acquired,
SUM(purchases) completed,SUM(attributed) attributed,1.0*SUM(clicks)/SUM(impressions) ctr,
1.0*SUM(purchases)/SUM(clicks) conversion,1.0*SUM(spend)/NULLIF(SUM(buyers),0) cac,
1.0*SUM(spend)/NULLIF(SUM(purchases),0) cpo,1.0*SUM(attributed)/SUM(spend) roas,
1.0*SUM(redeemed)/NULLIF(SUM(purchases),0) utilization
FROM campaigns c JOIN a ON a.campaign=c.campaign GROUP BY c.campaign ORDER BY c.campaign;

-- Ads_channel | Simulated
WITH a AS (SELECT campaign,SUM(acquired) buyers,SUM(purchase) purchases,SUM(net) attributed,
SUM(CASE WHEN discount>0 THEN 1 ELSE 0 END) redeemed FROM journey GROUP BY campaign)
SELECT c.channel,SUM(impressions) impressions,SUM(clicks) clicks,SUM(spend) spend,SUM(buyers) acquired,
SUM(purchases) completed,SUM(attributed) attributed,1.0*SUM(clicks)/SUM(impressions) ctr,
1.0*SUM(purchases)/SUM(clicks) conversion,1.0*SUM(spend)/NULLIF(SUM(buyers),0) cac,
1.0*SUM(spend)/NULLIF(SUM(purchases),0) cpo,1.0*SUM(attributed)/SUM(spend) roas,
1.0*SUM(redeemed)/NULLIF(SUM(purchases),0) utilization
FROM campaigns c JOIN a ON a.campaign=c.campaign GROUP BY c.channel ORDER BY c.channel;

-- Ads_month | Simulated
WITH a AS (SELECT campaign,SUM(acquired) buyers,SUM(purchase) purchases,SUM(net) attributed,
SUM(CASE WHEN discount>0 THEN 1 ELSE 0 END) redeemed FROM journey GROUP BY campaign)
SELECT c.month,SUM(impressions) impressions,SUM(clicks) clicks,SUM(spend) spend,SUM(buyers) acquired,
SUM(purchases) completed,SUM(attributed) attributed,1.0*SUM(clicks)/SUM(impressions) ctr,
1.0*SUM(purchases)/SUM(clicks) conversion,1.0*SUM(spend)/NULLIF(SUM(buyers),0) cac,
1.0*SUM(spend)/NULLIF(SUM(purchases),0) cpo,1.0*SUM(attributed)/SUM(spend) roas,
1.0*SUM(redeemed)/NULLIF(SUM(purchases),0) utilization
FROM campaigns c JOIN a ON a.campaign=c.campaign GROUP BY c.month ORDER BY c.month;
