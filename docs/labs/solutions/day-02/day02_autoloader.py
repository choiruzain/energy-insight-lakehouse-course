# Databricks notebook source
# 1b Create the folder
# The folder for today's files, inside Day 1's volume
FOLDER = "/Volumes/workspace/grid/raw/price_demand"

# Make the folder (no error if it already exists)
dbutils.fs.mkdirs(FOLDER)

# COMMAND ----------

# 1c Download July 2024 to June 2025
# os checks which files exist; requests fetches web pages
import os
import requests

# Where the files come from
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# Twelve months: July 2024 to June 2025
MONTHS = [f"2024{m:02d}" for m in range(7, 13)]
MONTHS += [f"2025{m:02d}" for m in range(1, 7)]

# The five NEM regions
REGIONS = ["NSW1", "QLD1", "SA1", "TAS1", "VIC1"]

for month in MONTHS:
    for region in REGIONS:
        name = f"PRICE_AND_DEMAND_{month}_{region}.csv"
        path = f"{FOLDER}/{name}"

        # Skip a file you already have, so the cell is safe to run again
        if os.path.exists(path):
            continue

        # Download the file (wait up to 60 seconds)
        data = requests.get(BASE + name, timeout=60,
                            headers={"User-Agent": "Mozilla/5.0"}).content

        # Stop if AEMO sent something other than the expected CSV
        assert data.startswith(b"REGION,SETTLEMENTDATE"), name

        # Save it in the folder, exactly as downloaded
        with open(path, "wb") as f:
            f.write(data)
    print(month, "done")

# COMMAND ----------

# 1d Check the raw files
# Count the files in the folder
print(len(os.listdir(FOLDER)), "files")

# Count the rows in all of them
print(spark.read.csv(FOLDER, header=True).count(), "rows")

# COMMAND ----------

# 2a Set the Bronze table and state folder
FOLDER = "/Volumes/workspace/grid/raw/price_demand"
# Use a separate table and state for this stream
from pyspark.sql import functions as F

TABLE = "workspace.grid.bronze_nem"
STATE = "/Volumes/workspace/grid/raw/day02_state"
COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]

# COMMAND ----------

# 2b Define Auto Loader
# Define the job once so both runs use exactly the same settings
def load_bronze():
    # Read the header and remember the CSV schema
    raw = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("cloudFiles.schemaLocation", STATE + "/schema")
        .option("cloudFiles.inferColumnTypes", "false")
        .option("header", "true")
        .load(FOLDER)
    )

    # Keep the five fields, the file name and the time we loaded it
    bronze = raw.select(
        *COLUMNS,
        F.col("_metadata.file_name").alias("source_file"),
        F.current_timestamp().alias("loaded_at"),
    )

    # Append the available data, then wait for the stream to finish
    query = (
        bronze.writeStream.format("delta")
        .outputMode("append")
        .option("checkpointLocation", STATE + "/checkpoint")
        .trigger(availableNow=True)
        .toTable(TABLE)
    )
    query.awaitTermination()

# COMMAND ----------

# 2c Run the first load
# Start the first load
load_bronze()

# COMMAND ----------

# 2c Verify the first load
# Count distinct file names and all rows in the saved table
def totals():
    return spark.table(TABLE).agg(
        F.countDistinct("source_file").alias("files"),
        F.count("*").alias("rows"),
    ).first()

# Check the totals and inspect one row from each region
before = totals()
print(before.files, before.rows)
display(spark.table(TABLE).dropDuplicates(["REGION"]))
assert tuple(before) == (60, 525600)

# COMMAND ----------

# 3 Run again with unchanged files
# Run the same load against the same 60 files
load_bronze()

# COMMAND ----------

# 3 Check for zero new rows
# Measure what the second run added
after = totals()
print(after.files - before.files, "new files")
print(after.rows - before.rows, "new rows")
assert tuple(before) == tuple(after) == (60, 525600)

# COMMAND ----------

# 4 Record the current version
# Show recent writes and remember the latest version before the test
history = spark.sql(f"DESCRIBE HISTORY {TABLE}")
display(history.select("version", "timestamp", "operation").limit(5))
old = history.select("version").orderBy(F.desc("version")).first()[0]
print("Keep version", old)

# COMMAND ----------

# 4 Insert, compare and remove one temporary row
# Remove the marked row even if the comparison fails
try:
    # Add just one marked row, leaving all five AEMO fields empty
    spark.sql(f"""
        INSERT INTO {TABLE} (source_file, loaded_at)
        VALUES ('__day02_demo__', current_timestamp())
    """)
    # Read the earlier snapshot and today's table side by side
    display(spark.sql(f"""
        SELECT 'before' AS snapshot, count(*) AS rows_seen
        FROM {TABLE} VERSION AS OF {old}
        UNION ALL
        SELECT 'now', count(*) FROM {TABLE}
    """))
finally:
    spark.sql(f"DELETE FROM {TABLE} WHERE source_file = '__day02_demo__'")

# COMMAND ----------

# 4 Verify the original count
# Verify the restored count and show the latest operations
assert spark.table(TABLE).count() == 525600
print("525600 rows")
display(spark.sql(f"DESCRIBE HISTORY {TABLE}")
        .select("version", "operation").limit(5))

# COMMAND ----------

# 5a Copy the JSON output into tests/bronze_schema.json
# Print the saved column names and types as one line of JSON
import json

print(json.dumps(spark.table(TABLE).dtypes))
