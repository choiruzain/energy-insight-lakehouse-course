# Databricks notebook source
import requests

targets = { "AEMO price files": "https://aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_202506_VIC1.csv","Azure management": "https://management.azure.com", }

# Try each site for up to 15 seconds and print whether it answered

for name, url in targets.items():

    try:

        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        print(f"{name:20} reached, HTTP {r.status_code}") 
    
    except Exception as e:

        print(f"{name:20} BLOCKED: {type(e).__name__}")

# COMMAND ----------

# requests fetches web pages
import requests

# Where the files go (the volume from step 2) and where they come from
VOLUME = "/Volumes/workspace/grid/raw"
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# One file per month: April, May and June 2025, Victoria (VIC1)
for month in ["202504", "202505", "202506"]:
    name = f"PRICE_AND_DEMAND_{month}_VIC1.csv"

    # Download the file (wait up to 60 seconds)
    data = requests.get(BASE + name, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).content

    # Stop if AEMO sent something other than the expected CSV (an error page, say)
    assert data.startswith(b"REGION,SETTLEMENTDATE"), f"{name}: not the expected CSV"

    # Save it in the volume, exactly as downloaded
    with open(f"{VOLUME}/{name}", "wb") as f:
        f.write(data)
    print(name, len(data) // 1024, "KB")

# COMMAND ----------

# in a new cell, lists three ﬁles of about 400 KB each.

display(dbutils.fs.ls("/Volumes/workspace/grid/raw/"))
# files = dbutils.fs.ls("/Volumes/workspace/grid/raw/")
# about_400kb = [f for f in files if 380*1024 <= f.size <= 420*1024][:3]
# display(about_400kb)

# COMMAND ----------

display(spark.read.csv("/Volumes/workspace/grid/raw/", header=True).limit(5))

# COMMAND ----------

# Spark's column functions (F) and windows, used in this and later steps
from pyspark.sql import functions as F, Window

# All three monthly files in the volume: * matches 202504, 202505 and 202506
RAW = "/Volumes/workspace/grid/raw/PRICE_AND_DEMAND_*_VIC1.csv"

# The five columns in AEMO's files, in order
COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]

# Read every column as text (STRING), so no row can fail to load,
# and add the name of the file each row came from
bronze = (
    spark.read.csv(RAW, header=True,
                   schema=", ".join(f"{c} STRING" for c in COLUMNS))
    .select(*COLUMNS, F.col("_metadata.file_name").alias("source_file"))
)

# Save it as a Delta table registered in Unity Catalog, replacing any earlier copy
bronze.write.mode("overwrite").saveAsTable("workspace.grid.bronze_price_demand")

# Count the rows in the saved table
print(spark.table("workspace.grid.bronze_price_demand").count())

# COMMAND ----------

# DBTITLE 1,Monthly summary
# Cast the bronze text columns to numbers and summarise each month
silver = (spark.table("workspace.grid.bronze_price_demand")
    .withColumn("settlement_ts", F.to_timestamp("SETTLEMENTDATE", "yyyy/MM/dd HH:mm:ss"))
    .withColumn("demand_mw", F.col("TOTALDEMAND").cast("double"))
    .withColumn("price_mwh", F.col("RRP").cast("double"))
    .withColumn("month", F.date_trunc("month", "settlement_ts")))

monthly = (silver.groupBy("month")
    .agg(F.count("*").alias("intervals"),
         F.round(F.avg("demand_mw"), 1).alias("avg_demand_mw"),
         F.round(F.avg("price_mwh"), 2).alias("avg_price_mwh"),
         F.round(F.min("price_mwh"), 2).alias("min_price_mwh"),
         F.round(F.max("price_mwh"), 2).alias("max_price_mwh"))
    .orderBy("month"))

display(monthly)

# COMMAND ----------

# DBTITLE 1,Daily averages
# Daily average demand and price across the quarter
daily = (silver.groupBy(F.date_trunc("day", "settlement_ts").alias("day"))
    .agg(F.round(F.avg("demand_mw"), 1).alias("avg_demand_mw"),
         F.round(F.avg("price_mwh"), 2).alias("avg_price_mwh"))
    .orderBy("day"))

display(daily)

# COMMAND ----------

b = spark.table("workspace.grid.bronze_price_demand")

typed = b.select(
    F.col("REGION").alias("region"),
    # AEMO writes 2025/06/12 18:05:00. Market time has no time zone, so TIMESTAMP_NTZ keeps it as written.
    F.expr(r"""
        CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$'
             THEN try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ)
        END
    """).alias("interval_end"),
    F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
    F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
    "source_file",
)

reason = (
    F.when(F.col("region").isNull(), "missing region")
    .when(F.col("interval_end").isNull(), "bad date")
    .when(F.col("demand_mw").isNull(), "missing demand")
    .when(F.col("price").isNull(), "missing price")
)
labelled = typed.withColumn("reject_reason", reason)

# The second copy of the same region and interval is a duplicate. Only good rows compete.
copy = F.row_number().over(
    Window.partitionBy("region", "interval_end", F.col("reject_reason").isNull())
    .orderBy("source_file", "demand_mw", "price")
)

checked = (
    labelled.withColumn("n", copy)
    .withColumn(
        "reject_reason",
        F.when(F.col("reject_reason").isNull() & (F.col("n") > 1), "duplicate")
        .otherwise(F.col("reject_reason")),
    )
    .drop("n")
)

# AEMO labels each interval by its END: the interval ending 00:00 belongs to the day before.
start = F.expr("interval_end - INTERVAL 5 MINUTES")
silver = (
    checked.where("reject_reason IS NULL")
    .drop("reject_reason")
    .withColumn("market_day", F.to_date(start))
    .withColumn("half_hour", F.hour(start) * 2 + F.floor(F.minute(start) / 30))
)

silver.write.mode("overwrite").saveAsTable("workspace.grid.silver_price_demand")
checked.where("reject_reason IS NOT NULL").write.mode("overwrite").saveAsTable("workspace.grid.rejected_price_demand")

# COMMAND ----------

counts = {
    t: spark.table(f"workspace.grid.{t}").count()
    for t in ["bronze_price_demand", "silver_price_demand", "rejected_price_demand"]
}
print(counts)

assert counts["bronze_price_demand"] == counts["silver_price_demand"] + counts["rejected_price_demand"]

# COMMAND ----------

# Build five test rows in memory only (nothing is saved to Unity Catalog)
cols = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "source_file"]

sample = spark.createDataFrame(
    [
        ("VIC1", "not a date", "5000", "100", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "abc", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", None, "100", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "100", "a.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "100", "b.csv"),
    ],
    cols,
)

# Apply the same typing, rejection and duplicate rules as Step 6
date_sql = (
    r"CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} "
    r"[0-9]{2}:[0-9]{2}:[0-9]{2}$' THEN "
    r"try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ) END"
)

s_typed = sample.select(
    F.col("REGION").alias("region"),
    F.expr(date_sql).alias("interval_end"),
    F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
    F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
    "source_file",
)

s_reason = (
    F.when(F.col("region").isNull(), "missing region")
    .when(F.col("interval_end").isNull(), "bad date")
    .when(F.col("demand_mw").isNull(), "missing demand")
    .when(F.col("price").isNull(), "missing price")
)
s_lab = s_typed.withColumn("reject_reason", s_reason)

s_win = Window.partitionBy(
    "region", "interval_end", F.col("reject_reason").isNull()
).orderBy("source_file", "demand_mw", "price")

s_checked = (
    s_lab.withColumn("n", F.row_number().over(s_win))
    .withColumn(
        "reject_reason",
        F.when(
            F.col("reject_reason").isNull() & (F.col("n") > 1),
            "duplicate",
        ).otherwise(F.col("reject_reason")),
    )
    .drop("n")
)

# Show the four rejected rows and the reason each was caught
display(s_checked.where("reject_reason IS NOT NULL"))

# COMMAND ----------

# Check the sample counts: 5 bronze = 1 silver + 4 rejected
s_counts = {
    "bronze": sample.count(),
    "silver": s_checked.where("reject_reason IS NULL").count(),
    "rejected": s_checked.where("reject_reason IS NOT NULL").count(),
}
print(s_counts)

assert s_counts["bronze"] == s_counts["silver"] + s_counts["rejected"]

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE workspace.grid.gold_daily AS
# MAGIC SELECT
# MAGIC     region,
# MAGIC     market_day,
# MAGIC     count(*)                AS intervals,
# MAGIC     round(avg(price), 2)    AS avg_price,
# MAGIC     max(price)              AS max_price,
# MAGIC     max(demand_mw)          AS peak_demand_mw,
# MAGIC     count_if(price > 5000)  AS intervals_over_5000
# MAGIC FROM workspace.grid.silver_price_demand
# MAGIC GROUP BY region, market_day;
# MAGIC
# MAGIC SELECT *
# MAGIC FROM workspace.grid.gold_daily
# MAGIC ORDER BY max_price DESC
# MAGIC LIMIT 5;

# COMMAND ----------




# COMMAND ----------

# MAGIC %sql 
# MAGIC SELECT count(*) AS half_hours_over_5000 FROM (
# MAGIC
# MAGIC SELECT market_day, half_hour, avg(price) AS avg_price
# MAGIC
# MAGIC FROM workspace.grid.silver_price_demand
# MAGIC
# MAGIC WHERE region = 'VIC1' AND market_day BETWEEN '2025-04-01' AND '2025-06-30'
# MAGIC
# MAGIC GROUP BY market_day, half_hour ) WHERE avg_price > 5000;