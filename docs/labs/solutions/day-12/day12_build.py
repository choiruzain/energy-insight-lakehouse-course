# Databricks notebook source
from pyspark.sql import functions as F

dbutils.widgets.text("months", "202506")
months = {m.strip() for m in dbutils.widgets.get("months").split(",")}
assert months == {"202506"}, "The reference checks require June 2025"
folder = "/Volumes/workspace/tf_lab/landing/aemo"
raw = spark.read.csv(f"{folder}/PRICE_AND_DEMAND_202506_*.csv", header=True)
readings = raw.select(
    F.col("REGION").alias("region"),
    F.to_timestamp("SETTLEMENTDATE", "yyyy/MM/dd HH:mm:ss").alias("end_time"),
    F.col("TOTALDEMAND").cast("double").alias("mw"),
    F.col("RRP").cast("double").alias("price"),
    "PERIODTYPE",
)

# AEMO labels the interval end. Midnight closes the previous market day.
daily = (
    readings.withColumn(
        "market_day", F.to_date(F.expr("end_time - INTERVAL 5 MINUTES"))
    )
    .groupBy("region", "market_day")
    .agg(
        F.count("*").alias("intervals"),
        F.avg("price").alias("avg_price"),
        F.max("price").alias("max_price"),
        F.max("mw").alias("peak_demand_mw"),
    )
)

assert daily.count() == 5 * 30
assert daily.filter("intervals <> 288").count() == 0
spike = daily.filter("region = 'VIC1' AND market_day = DATE '2025-06-12'")
assert spike.first().max_price == 17500

table = "workspace.tf_lab.gold_daily"
daily.write.format("delta").mode("overwrite").saveAsTable(table)

# COMMAND ----------

def prices(frame):
    return frame.select(
        "region", "market_day", F.round("max_price", 2).alias("price")
    )


reference = spark.table("workspace.grid.gold_daily_nem").filter(
    "market_day BETWEEN DATE '2025-06-01' AND DATE '2025-06-30'"
)
matches = prices(spark.table(table)).join(
    prices(reference), ["region", "market_day", "price"], "left_semi"
).count()
print(f"{matches} of 150 daily maximum prices match")
assert matches == 150
