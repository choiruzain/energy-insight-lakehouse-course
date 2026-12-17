"""Cleaning rules shared by the local version and the Databricks version.

Nothing here may depend on where it runs: no file paths, no Spark settings.
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

RAW_COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]
RAW_SCHEMA = ", ".join(f"{c} STRING" for c in RAW_COLUMNS)


def read_raw(spark, path: str) -> DataFrame:
    """Bronze: rows exactly as AEMO publishes them, plus the file each came from."""
    return (spark.read.csv(path, header=True, schema=RAW_SCHEMA)
            .select(*RAW_COLUMNS, F.col("_metadata.file_name").alias("source_file")))


def check_rows(raw: DataFrame) -> DataFrame:
    """Convert types and label each row: reject_reason is empty (null) for good rows."""
    # TIMESTAMP_NTZ has no time zone, so market time (UTC+10) is never shifted by the computer's setting.
    typed = raw.select(
        F.col("REGION").alias("region"),
        F.expr(r"""CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$'
                   THEN try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ) END""").alias("interval_end"),
        F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
        F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
        "source_file",
    )
    reason = (F.when(F.col("region").isNull(), "missing region")
              .when(F.col("interval_end").isNull(), "bad date")
              .when(F.col("demand_mw").isNull(), "missing demand")
              .when(F.col("price").isNull(), "missing price"))
    labelled = typed.withColumn("reject_reason", reason)
    # Only good rows compete for a place, so a broken row can never push out a good one.
    copy_number = F.row_number().over(
        Window.partitionBy("region", "interval_end", F.col("reject_reason").isNull())
        .orderBy("source_file", "demand_mw", "price"))
    return (labelled.withColumn("copy_number", copy_number)
            .withColumn("reject_reason", F.when(F.col("reject_reason").isNull() & (F.col("copy_number") > 1), "duplicate")
                        .otherwise(F.col("reject_reason")))
            .drop("copy_number"))


def silver(checked: DataFrame) -> DataFrame:
    """Good rows only. AEMO labels each interval by its END, so 00:00 belongs to the day before."""
    start = F.expr("interval_end - INTERVAL 5 MINUTES")
    return (checked.where("reject_reason IS NULL").drop("reject_reason")
            .withColumn("market_day", F.to_date(start))
            .withColumn("half_hour", F.hour(start) * 2 + F.floor(F.minute(start) / 30)))


def rejected(checked: DataFrame) -> DataFrame:
    return checked.where("reject_reason IS NOT NULL")


def gold_daily(clean: DataFrame) -> DataFrame:
    """One row per region and day."""
    return clean.groupBy("region", "market_day").agg(
        F.count("*").alias("intervals"),
        F.round(F.avg("price"), 2).alias("avg_price"),
        F.max("price").alias("max_price"),
        F.max("demand_mw").alias("peak_demand_mw"),
        F.count_if(F.col("price") > 5000).alias("intervals_over_5000"),
    )


def high_price_half_hours(clean: DataFrame, limit: float = 5000) -> DataFrame:
    """Half-hours whose average price is above the limit, the measure the AER reports on."""
    return (clean.groupBy("region", "market_day", "half_hour").agg(F.avg("price").alias("avg_price"))
            .where(F.col("avg_price") > limit))
