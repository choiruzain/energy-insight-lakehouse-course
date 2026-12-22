-- Queries behind analysis/vic-price-spike.md. Run in a Databricks SQL editor or notebook.
-- Table: workspace.grid.silver_nem (5-minute price and demand, 5 regions, July 2024 to June 2025)

-- 1. Victoria: how rare are prices above $5,000, and what share of the spot cost do they carry?
SELECT count(*) AS intervals,
       sum(CASE WHEN price > 5000 THEN 1 ELSE 0 END) AS intervals_over_5000,
       round(100 * sum(CASE WHEN price > 5000 THEN 1 ELSE 0 END) / count(*), 3) AS pct_intervals,
       round(100 * sum(CASE WHEN price > 5000 THEN price * demand_mw ELSE 0 END)
                 / sum(price * demand_mw), 1) AS pct_spot_cost
FROM workspace.grid.silver_nem
WHERE region = 'VIC1';

-- 2. Victoria: median price and spike count by demand group (10 equal groups)
WITH v AS (
  SELECT price, demand_mw, ntile(10) OVER (ORDER BY demand_mw, interval_end) AS demand_group
  FROM workspace.grid.silver_nem WHERE region = 'VIC1')
SELECT demand_group, round(min(demand_mw)) AS from_mw, round(max(demand_mw)) AS to_mw,
       percentile_approx(price, 0.5) AS median_price,
       sum(CASE WHEN price > 5000 THEN 1 ELSE 0 END) AS intervals_over_5000
FROM v GROUP BY demand_group ORDER BY demand_group;

-- 3. Victoria: the highest-demand days and their highest price
SELECT market_day, round(max(demand_mw)) AS peak_demand_mw, max(price) AS max_price
FROM workspace.grid.silver_nem WHERE region = 'VIC1'
GROUP BY market_day ORDER BY max(demand_mw) DESC, market_day LIMIT 8;

-- 4. Days with peak demand above 8,000 MW, and how many of them had a spike
WITH d AS (
  SELECT market_day, max(price) AS max_price, max(demand_mw) AS peak_mw
  FROM workspace.grid.silver_nem WHERE region = 'VIC1' GROUP BY market_day)
SELECT count(*) AS days_over_8000_mw, sum(CASE WHEN max_price > 5000 THEN 1 ELSE 0 END) AS with_spike
FROM d WHERE peak_mw > 8000;

-- 5. Victoria, 10 to 15 June 2025: highest price, peak demand and when
SELECT market_day, max(price) AS max_price, max(demand_mw) AS peak_demand_mw,
       max_by(date_format(interval_end, 'HH:mm'), price) AS at_max_price
FROM workspace.grid.silver_nem
WHERE region = 'VIC1' AND market_day BETWEEN '2025-06-10' AND '2025-06-15'
GROUP BY market_day ORDER BY market_day;

-- 6. All regions, evening of 12 June 2025
SELECT interval_end, region, price
FROM workspace.grid.silver_nem
WHERE market_day = '2025-06-12' AND interval_end BETWEEN '2025-06-12 16:00' AND '2025-06-12 22:00'
ORDER BY interval_end, region;

-- 7. Victoria: hour of day of intervals above $5,000 (the interval ending at 18:00 belongs to hour 17)
SELECT hour(interval_end - INTERVAL 5 MINUTES) AS hour, count(*) AS intervals_over_5000
FROM workspace.grid.silver_nem WHERE region = 'VIC1' AND price > 5000
GROUP BY hour ORDER BY hour;

-- 8. Every region: intervals above $5,000 and their share of spot cost
SELECT region, sum(CASE WHEN price > 5000 THEN 1 ELSE 0 END) AS intervals_over_5000,
       round(100 * sum(CASE WHEN price > 5000 THEN price * demand_mw ELSE 0 END)
                 / sum(price * demand_mw), 1) AS pct_spot_cost
FROM workspace.grid.silver_nem GROUP BY region ORDER BY region;
