# Databricks notebook source
# Check Day 2 before starting. Run one cell at a time.
grid = "workspace.grid."
print(spark.table(grid + "bronze_nem").count())
assert spark.table(grid + "bronze_nem").count() == 525600

# COMMAND ----------

# Make seven practice rows with the Day 2 columns.
from pyspark.sql import functions as F

a = "practice_a.csv"
b = "practice_b.csv"
t = "2025/06/12 00:05:00"
rows = [
    ("VIC1", t, "5000", "80", "TRADE", a),
    ("VIC1", t, "5000", "80", "TRADE", b),
    ("VIC1", "2025/02/30 00:05:00", "5000", "80", "TRADE", a),
    ("VIC1", t, None, "80", "TRADE", a),
    ("VIC1", t, "5000", "abc", "TRADE", a),
    (None, t, "5000", "80", "TRADE", a),
    ("VIC1", "2025/06/12 00:35:00", "5100", "20000", "TRADE", a),
]
schema = (
    "REGION STRING, SETTLEMENTDATE STRING, TOTALDEMAND STRING, "
    "RRP STRING, PERIODTYPE STRING, source_file STRING"
)
practice = spark.createDataFrame(rows, schema)
practice = practice.withColumn("loaded_at", F.current_timestamp())
practice.write.mode("overwrite").saveAsTable(grid + "bronze_nem_practice")
print(spark.table(grid + "bronze_nem_practice").count())

# COMMAND ----------

# After the practice update, account for every row.
def reconcile():
    names = ["checked_nem", "silver_nem", "rejected_nem"]
    checked, silver, rejected = [spark.table(grid + n).count() for n in names]
    print(checked, silver, rejected)
    assert checked == silver + rejected
    return checked, silver, rejected


assert reconcile() == (7, 2, 5)
spark.table(grid + "rejected_nem").groupBy("reject_reason").count().show()
spark.table(grid + "silver_nem").select("source_file", "price").show()

# COMMAND ----------

# Read the saved views and print exact counts
grid = "workspace.grid."
names = ["checked_nem", "silver_nem", "rejected_nem"]

counts = [spark.table(grid + name).count() for name in names]
print(*counts)

# Verify the expected real-data counts
assert counts == [525600, 525600, 0]

# Read the Gold materialised view
gold = spark.table(grid + "gold_daily_nem")

# Count days by region and number of intervals
gold.groupBy("region", "intervals").count().show()

# Verify the total number of Gold rows
days = gold.count()
print(days, "Gold rows")
assert days == 1825

# Verify every day contains 288 intervals
assert gold.where("intervals <> 288").count() == 0

# COMMAND ----------

# Create the target only after checking the real input.
assert spark.table(grid + "silver_nem").count() == 525600

spark.sql("""
CREATE TABLE IF NOT EXISTS workspace.grid.price_spikes (
    region STRING, market_day DATE, half_hour BIGINT,
    avg_price DOUBLE
) USING DELTA
""")

# COMMAND ----------

# Run this cell twice. Average decimal prices for repeatable sums.
assert spark.table(grid + "silver_nem").count() == 525600

display(spark.sql("""
MERGE INTO workspace.grid.price_spikes AS t
USING (
    SELECT region, market_day, half_hour,
           CAST(avg(CAST(price AS DECIMAL(20,8))) AS DOUBLE) AS avg_price
    FROM workspace.grid.silver_nem
    GROUP BY region, market_day, half_hour
    HAVING avg_price > 5000
) AS s
ON t.region = s.region
AND t.market_day = s.market_day
AND t.half_hour = s.half_hour
WHEN MATCHED AND t.avg_price <> s.avg_price
    THEN UPDATE SET avg_price = s.avg_price
WHEN NOT MATCHED THEN INSERT *
"""))

# COMMAND ----------

# Compare the year with the Victorian quarter from Day 1.
spikes = spark.table(grid + "price_spikes")
spikes.groupBy("region").count().orderBy("region").show()
print(spikes.count())
vic = spikes.where("region = 'VIC1'").where(
    "market_day BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'"
)
print(vic.count())
assert spikes.count() == 154 and vic.count() == 15

# COMMAND ----------

# Only after the real update, remove the practice input.
assert spark.table(grid + "silver_nem").count() == 525600
spark.sql("DROP TABLE IF EXISTS workspace.grid.bronze_nem_practice")
