# Databricks notebook source
# Starter for Day 2: the answers are taken out. Follow the Day 2 sheet and fill in each TODO.
# 1b Create the folder
# The folder for today's files, inside Day 1's volume
FOLDER = "/Volumes/workspace/grid/raw/price_demand"

# Make the folder (no error if it already exists)
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 1c Download July 2024 to June 2025
# os checks which files exist; requests fetches web pages
import os
import requests

# Where the files come from
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# Twelve months: July 2024 to June 2025
MONTHS = ...  # TODO (see the Day 2 sheet)
# TODO: write this part (see the Day 2 sheet)
# The five NEM regions
REGIONS = ...  # TODO (see the Day 2 sheet)

# TODO: write this part (see the Day 2 sheet)
        # Skip a file you already have, so the cell is safe to run again
        # Download the file (wait up to 60 seconds)
        # Stop if AEMO sent something other than the expected CSV
        # Save it in the folder, exactly as downloaded

# COMMAND ----------

# 1d Check the raw files
# Count the files in the folder
# TODO: write this part (see the Day 2 sheet)
# Count the rows in all of them
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 2a Set the Bronze table and state folder
FOLDER = "/Volumes/workspace/grid/raw/price_demand"
# Use a separate table and state for this stream
from pyspark.sql import functions as F

TABLE = "workspace.grid.bronze_nem"
STATE = "/Volumes/workspace/grid/raw/day02_state"
COLUMNS = ...  # TODO (see the Day 2 sheet)

# COMMAND ----------

# 2b Define Auto Loader
# Define the job once so both runs use exactly the same settings
def load_bronze():
    ...  # TODO: write this function (see the Day 2 sheet)
    # Read the header and remember the CSV schema
    # TODO: write this part (see the Day 2 sheet)
    # Keep the five fields, the file name and the time we loaded it
    # Append the available data, then wait for the stream to finish

# COMMAND ----------

# 2c Run the first load
# Start the first load
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 2c Verify the first load
# Count distinct file names and all rows in the saved table
def totals():
    ...  # TODO: write this function (see the Day 2 sheet)
    # TODO: write this part (see the Day 2 sheet)
# Check the totals and inspect one row from each region
# TODO: write this part (see the Day 2 sheet)
assert tuple(before) == (60, 525600)

# COMMAND ----------

# 3 Run again with unchanged files
# Run the same load against the same 60 files
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 3 Check for zero new rows
# Measure what the second run added
# TODO: write this part (see the Day 2 sheet)
assert tuple(before) == tuple(after) == (60, 525600)

# COMMAND ----------

# 4 Record the current version
# Show recent writes and remember the latest version before the test
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 4 Insert, compare and remove one temporary row
# Remove the marked row even if the comparison fails
# TODO: write this part (see the Day 2 sheet)
    # Add just one marked row, leaving all five AEMO fields empty
    # Read the earlier snapshot and today's table side by side

# COMMAND ----------

# 4 Verify the original count
# Verify the restored count and show the latest operations
assert spark.table(TABLE).count() == 525600
# TODO: write this part (see the Day 2 sheet)

# COMMAND ----------

# 5a Copy the JSON output into tests/bronze_schema.json
# Print the saved column names and types as one line of JSON
import json

# TODO: write this part (see the Day 2 sheet)
