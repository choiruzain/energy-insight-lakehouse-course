# Databricks notebook source
# Starter for Day 1: the answers are taken out. Follow the Day 1 sheet and fill in each TODO.
import requests

# TODO: write this part (see the Day 1 sheet)
# Try each site for up to 15 seconds and print whether it answered

# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# requests fetches web pages
import requests

# Where the files go (the volume from step 2) and where they come from
VOLUME = "/Volumes/workspace/grid/raw"
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# One file per month: April, May and June 2025, Victoria (VIC1)
# TODO: write this part (see the Day 1 sheet)
    # Download the file (wait up to 60 seconds)
    # Stop if AEMO sent something other than the expected CSV (an error page, say)
    # Save it in the volume, exactly as downloaded

# COMMAND ----------

# in a new cell, lists three ﬁles of about 400 KB each.

# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# Spark's column functions (F) and windows, used in this and later steps
from pyspark.sql import functions as F, Window

# All three monthly files in the volume: * matches 202504, 202505 and 202506
RAW = "/Volumes/workspace/grid/raw/PRICE_AND_DEMAND_*_VIC1.csv"

# The five columns in AEMO's files, in order
COLUMNS = ...  # TODO (see the Day 1 sheet)

# Read every column as text (STRING), so no row can fail to load,
# and add the name of the file each row came from
# TODO: write this part (see the Day 1 sheet)
# Save it as a Delta table registered in Unity Catalog, replacing any earlier copy
# TODO: write this part (see the Day 1 sheet)
# Count the rows in the saved table
# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# DBTITLE 1,Monthly summary
# Cast the bronze text columns to numbers and summarise each month
# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# DBTITLE 1,Daily averages
# Daily average demand and price across the quarter
# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# TODO: write this part (see the Day 1 sheet)
    # AEMO writes 2025/06/12 18:05:00. Market time has no time zone, so TIMESTAMP_NTZ keeps it as written.
# The second copy of the same region and interval is a duplicate. Only good rows compete.
# TODO: write this part (see the Day 1 sheet)
# AEMO labels each interval by its END: the interval ending 00:00 belongs to the day before.
# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# TODO: write this part (see the Day 1 sheet)
assert counts["bronze_price_demand"] == counts["silver_price_demand"] + counts["rejected_price_demand"]

# COMMAND ----------

# Build five test rows in memory only (nothing is saved to Unity Catalog)
# TODO: write this part (see the Day 1 sheet)
# Apply the same typing, rejection and duplicate rules as Step 6
# TODO: write this part (see the Day 1 sheet)
# Show the four rejected rows and the reason each was caught
# TODO: write this part (see the Day 1 sheet)

# COMMAND ----------

# Check the sample counts: 5 bronze = 1 silver + 4 rejected
# TODO: write this part (see the Day 1 sheet)
assert s_counts["bronze"] == s_counts["silver"] + s_counts["rejected"]

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: write this query (see the Day 1 sheet)

# COMMAND ----------

# COMMAND ----------

# MAGIC %sql
# MAGIC -- TODO: write this query (see the Day 1 sheet)
