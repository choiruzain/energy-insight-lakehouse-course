# Databricks notebook source
# Starter for Day 3: the answers are taken out. Follow the Day 3 sheet and fill in each TODO.
# Check Day 2 before starting. Run one cell at a time.
grid = "workspace.grid."
# TODO: write this part (see the Day 3 sheet)
assert spark.table(grid + "bronze_nem").count() == 525600

# COMMAND ----------

# Make seven practice rows with the Day 2 columns.
from pyspark.sql import functions as F

a = "practice_a.csv"
b = "practice_b.csv"
t = "2025/06/12 00:05:00"
# TODO: write this part (see the Day 3 sheet)

# COMMAND ----------

# After the practice update, account for every row.
def reconcile():
    ...  # TODO: write this function (see the Day 3 sheet)
    # TODO: write this part (see the Day 3 sheet)
assert reconcile() == (7, 2, 5)
# TODO: write this part (see the Day 3 sheet)

# COMMAND ----------

# Read the saved views and print exact counts
grid = "workspace.grid."
# TODO: write this part (see the Day 3 sheet)
# Verify the expected real-data counts
assert counts == [525600, 525600, 0]

# Read the Gold materialised view
# TODO: write this part (see the Day 3 sheet)
# Count days by region and number of intervals
# TODO: write this part (see the Day 3 sheet)
# Verify the total number of Gold rows
# TODO: write this part (see the Day 3 sheet)
assert days == 1825

# Verify every day contains 288 intervals
assert gold.where("intervals <> 288").count() == 0

# COMMAND ----------

# Create the target only after checking the real input.
assert spark.table(grid + "silver_nem").count() == 525600

# TODO: write this part (see the Day 3 sheet)

# COMMAND ----------

# Run this cell twice. Average decimal prices for repeatable sums.
assert spark.table(grid + "silver_nem").count() == 525600

# TODO: write this part (see the Day 3 sheet)

# COMMAND ----------

# Compare the year with the Victorian quarter from Day 1.
# TODO: write this part (see the Day 3 sheet)
assert spikes.count() == 154 and vic.count() == 15

# COMMAND ----------

# Only after the real update, remove the practice input.
assert spark.table(grid + "silver_nem").count() == 525600
# TODO: write this part (see the Day 3 sheet)
