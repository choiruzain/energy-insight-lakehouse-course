# Databricks notebook source
# Run by the nem_daily Job after the pipeline. A failed check fails the run,
# and the failure alert sends an email.
grid = "workspace.grid."
gold = spark.table(grid + "gold_daily_nem")

# Every region has every day from July 2024 to June 2025
missing = spark.sql(f"""
SELECT r.region, d.day
FROM (SELECT DISTINCT region FROM {grid}gold_daily_nem) r
CROSS JOIN (
  SELECT explode(sequence(DATE'2024-07-01', DATE'2025-06-30')) AS day
) d
LEFT ANTI JOIN {grid}gold_daily_nem g
  ON g.region = r.region AND g.market_day = d.day
""")

# Every day has all 288 five-minute intervals
short = gold.where("intervals <> 288")
print(missing.count(), "missing days,", short.count(), "incomplete days")
assert missing.count() == 0, "Some days are missing"
assert short.count() == 0, "Some days are incomplete"
