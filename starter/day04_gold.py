# Databricks notebook source
# Starter for Day 4: the answers are taken out. Follow the Day 4 sheet and fill in each TODO.
# MAGIC %md
# MAGIC # Day 4: Gold model, speed-up and checks
# MAGIC Run one cell at a time, top to bottom.

# COMMAND ----------

# 1a Check the two Gold tables from Day 3
grid = "workspace.grid."
# TODO: write this part (see the Day 4 sheet)
assert (gold.count(), spikes.count()) == (1825, 154)

# COMMAND ----------

# 1b Build the third Gold table: one row per region and month
# TODO: write this part (see the Day 4 sheet)
assert monthly.count() == 60

# COMMAND ----------

# 2a Copy Silver into 200 small files, as many small loads would
import time

SMALL = ...  # TODO (see the Day 4 sheet)
# TODO: write this part (see the Day 4 sheet)
# The same question asked before and after
QUERY = ...  # TODO (see the Day 4 sheet)

def measure():
    ...  # TODO: write this function (see the Day 4 sheet)
    # Count the files, then time the query
    # TODO: write this part (see the Day 4 sheet)

# COMMAND ----------

# 2b Cluster by the columns we filter on, then compact the files
# TODO: write this part (see the Day 4 sheet)
assert after[2] == before[2] == 17500 and after[0] < before[0]

# COMMAND ----------

# 5a Look for missing or incomplete days in Gold
# TODO: write this part (see the Day 4 sheet)
assert missing.count() == 0 and short.count() == 0
