# Databricks notebook source
# Starter for Day 5: the answers are taken out. Follow the Day 5 sheet and fill in each TODO.
# 1a. Describe each Silver and Gold table in one sentence
T = "workspace.grid."
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# 1b. Describe the columns people ask about most
# silver_nem and gold_daily_nem come from the pipeline, so they are materialized views
# TODO: write this part (see the Day 5 sheet)
# gold_monthly_nem is an ordinary table
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# Check step 1: read the comments back
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# 2a. Tag each table with where it came from and its layer
# TODO: write this part (see the Day 5 sheet)
# 2b. Tag the region column: it holds no personal information
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# Check step 2: list the tags
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# 3b. Let the nem_readers group read Gold, and nothing else
G = "`nem_readers`"
# TODO: write this part (see the Day 5 sheet)

# COMMAND ----------

# Check step 3: which tables can nem_readers read?
# TODO: write this part (see the Day 5 sheet)
