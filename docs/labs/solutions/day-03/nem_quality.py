# Read the input selected in Settings.
from pyspark import pipelines as dp
from pyspark.sql import Window, functions as F

SOURCE = spark.conf.get("nem.source_table")
DATE = "^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$"

# Count failures without removing rows.
RULES = {
    "has_region": "region IS NOT NULL",
    "valid_date": "interval_end IS NOT NULL",
    "has_demand": "demand_mw IS NOT NULL",
    "has_price": "price IS NOT NULL",
    "not_duplicate": "NOT (reject_reason <=> 'duplicate')",
    "price_in_range": "price IS NULL OR price BETWEEN -1000 AND 17500",
}


@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
@dp.expect_all(RULES)
def checked_nem():
    # Check the date format before parsing market time.
    end = F.when(
        F.col("SETTLEMENTDATE").rlike(DATE),
        F.expr("try_cast(replace(SETTLEMENTDATE,'/','-') AS TIMESTAMP_NTZ)")
    )
    typed = spark.read.table(SOURCE).select(
        F.col("REGION").alias("region"),
        end.alias("interval_end"),
        F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
        F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
        "source_file",
    )
    # Keep the first reason in this order.
    reason = (
        F.when(F.col("region").isNull(), "missing region")
        .when(F.col("interval_end").isNull(), "bad date")
        .when(F.col("demand_mw").isNull(), "missing demand")
        .when(F.col("price").isNull(), "missing price")
    )
    # Rank valid rows separately so a broken row cannot win.
    good = F.col("reject_reason").isNull()
    window = Window.partitionBy("region", "interval_end", good).orderBy(
        "source_file", "demand_mw", "price"
    )
    return (
        typed.withColumn("reject_reason", reason)
        .withColumn("n", F.row_number().over(window))
        .withColumn(
            "reject_reason",
            F.when(good & (F.col("n") > 1), "duplicate")
            .otherwise(F.col("reject_reason")),
        )
        .drop("n")
    )


# Save failures from the complete input.
@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
def rejected_nem():
    return spark.read.table("checked_nem").where("reject_reason IS NOT NULL")


# Let the expectation count and remove failures from Silver.
@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
@dp.expect_or_drop("good_row", "reject_reason IS NULL")
def silver_nem():
    # Use the interval start, so midnight belongs to yesterday.
    start = F.expr("interval_end - INTERVAL 5 MINUTES")
    slot = F.hour(start) * 2 + F.floor(F.minute(start) / 30)
    return (
        spark.read.table("checked_nem")
        .withColumn("market_day", F.to_date(start))
        .withColumn("half_hour", slot)
    )


# Summarise each region and day.
@dp.materialized_view
def gold_daily_nem():
    return spark.read.table("silver_nem").groupBy("region", "market_day").agg(
        F.count("*").alias("intervals"),
        F.round(F.avg("price"), 2).alias("avg_price"),
        F.max("price").alias("max_price"),
        F.max("demand_mw").alias("peak_demand_mw"),
        F.count_if(F.col("price") > 5000).alias("intervals_over_5000"),
    )
