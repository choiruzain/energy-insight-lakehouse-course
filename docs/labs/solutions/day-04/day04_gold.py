# Databricks notebook source
# MAGIC %md
# MAGIC # Day 4: Gold model, speed-up and checks
# MAGIC Run one cell at a time, top to bottom.

# COMMAND ----------

# 1a Check the two Gold tables from Day 3
grid = "workspace.grid."
gold = spark.table(grid + "gold_daily_nem")
spikes = spark.table(grid + "price_spikes")
print(gold.count(), "daily rows")
print(spikes.count(), "price spike half-hours")
assert (gold.count(), spikes.count()) == (1825, 154)

# COMMAND ----------

# 1b Build the third Gold table: one row per region and month
spark.sql(f"""
CREATE OR REPLACE TABLE {grid}gold_monthly_nem AS
SELECT region,
       date_trunc('month', market_day) AS month,
       round(avg(avg_price), 2) AS avg_price,
       max(max_price) AS max_price,
       max(peak_demand_mw) AS peak_demand_mw,
       sum(intervals_over_5000) AS intervals_over_5000
FROM {grid}gold_daily_nem
GROUP BY region, date_trunc('month', market_day)
""")
monthly = spark.table(grid + "gold_monthly_nem")
print(monthly.count(), "monthly rows")
assert monthly.count() == 60

# COMMAND ----------

# 2a Copy Silver into 200 small files, as many small loads would
import time

SMALL = grid + "silver_small_files"
(spark.table(grid + "silver_nem").repartition(200)
    .write.mode("overwrite").saveAsTable(SMALL))

# The same question asked before and after
QUERY = f"""
SELECT max(price) AS top FROM {SMALL}
WHERE region = 'VIC1' AND market_day = DATE'2025-06-12'
"""

def measure():
    # Count the files, then time the query
    files = spark.sql(f"DESCRIBE DETAIL {SMALL}").first().numFiles
    start = time.time()
    top = spark.sql(QUERY).first().top
    return files, round(time.time() - start, 2), top

before = measure()
print("before: files, seconds, answer =", before)

# COMMAND ----------

# 2b Cluster by the columns we filter on, then compact the files
spark.sql(f"ALTER TABLE {SMALL} CLUSTER BY (region, market_day)")
spark.sql(f"OPTIMIZE {SMALL} FULL")
after = measure()
print("before: files, seconds, answer =", before)
print("after:  files, seconds, answer =", after)
assert after[2] == before[2] == 17500 and after[0] < before[0]

# COMMAND ----------

# 5a Look for missing or incomplete days in Gold
missing = spark.sql(f"""
SELECT r.region, d.day
FROM (SELECT DISTINCT region FROM {grid}gold_daily_nem) r
CROSS JOIN (
  SELECT explode(sequence(DATE'2024-07-01', DATE'2025-06-30')) AS day
) d
LEFT ANTI JOIN {grid}gold_daily_nem g
  ON g.region = r.region AND g.market_day = d.day
""")
short = spark.table(grid + "gold_daily_nem").where("intervals <> 288")
print(missing.count(), "missing days")
print(short.count(), "incomplete days")
assert missing.count() == 0 and short.count() == 0
