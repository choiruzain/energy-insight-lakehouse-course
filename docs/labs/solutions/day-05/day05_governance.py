# Databricks notebook source
# 1a. Describe each Silver and Gold table in one sentence
T = "workspace.grid."
spark.sql(f"COMMENT ON TABLE {T}silver_nem IS 'Checked 5-minute NEM prices and demand from AEMO, 5 regions, July 2024 to June 2025'")
spark.sql(f"COMMENT ON TABLE {T}gold_daily_nem IS 'One row per region and day: average and highest price, peak demand'")
spark.sql(f"COMMENT ON TABLE {T}gold_monthly_nem IS 'One row per region and month, built from gold_daily_nem'")
spark.sql(f"COMMENT ON TABLE {T}price_spikes IS 'One row per region and half-hour with an average price above $5,000/MWh'")
print("Table comments added")

# COMMAND ----------

# 1b. Describe the columns people ask about most
# silver_nem and gold_daily_nem come from the pipeline, so they are materialized views
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN price COMMENT 'Regional reference price, $/MWh'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN demand_mw COMMENT 'Total demand in the region, MW'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN market_day COMMENT 'Trading day; 00:00 belongs to the day before'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}gold_daily_nem ALTER COLUMN intervals COMMENT 'Readings that day; 288 means complete'")
# gold_monthly_nem is an ordinary table
spark.sql(f"ALTER TABLE {T}gold_monthly_nem ALTER COLUMN avg_price COMMENT 'Average of the daily average prices, $/MWh'")
print("Column comments added")

# COMMAND ----------

# Check step 1: read the comments back
spark.sql("""
SELECT table_name, comment FROM workspace.information_schema.tables
WHERE table_schema = 'grid' AND table_name IN ('silver_nem', 'gold_daily_nem', 'gold_monthly_nem', 'price_spikes')
ORDER BY table_name
""").show(truncate=False)

# COMMAND ----------

# 2a. Tag each table with where it came from and its layer
for table, layer in [("silver_nem", "silver"), ("gold_daily_nem", "gold"),
                     ("gold_monthly_nem", "gold"), ("price_spikes", "gold")]:
    spark.sql(f"ALTER TABLE {T}{table} SET TAGS ('source' = 'AEMO', 'layer' = '{layer}')")

# 2b. Tag the region column: it holds no personal information
for table in ["silver_nem", "gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    spark.sql(f"ALTER TABLE {T}{table} ALTER COLUMN region SET TAGS ('pii' = 'false')")
print("Tags added")

# COMMAND ----------

# Check step 2: list the tags
spark.sql("""
SELECT table_name, tag_name, tag_value FROM workspace.information_schema.table_tags
WHERE schema_name = 'grid' ORDER BY table_name, tag_name
""").show()
spark.sql("""
SELECT table_name, column_name, tag_name, tag_value FROM workspace.information_schema.column_tags
WHERE schema_name = 'grid' ORDER BY table_name
""").show()

# COMMAND ----------

# 3b. Let the nem_readers group read Gold, and nothing else
G = "`nem_readers`"
spark.sql(f"GRANT USE CATALOG ON CATALOG workspace TO {G}")
spark.sql(f"GRANT USE SCHEMA ON SCHEMA workspace.grid TO {G}")
for table in ["gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    spark.sql(f"GRANT SELECT ON TABLE {T}{table} TO {G}")
print("Grants added")

# COMMAND ----------

# Check step 3: which tables can nem_readers read?
for table in ["bronze_nem", "silver_nem", "rejected_nem", "gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    rows = spark.sql(f"SHOW GRANTS ON TABLE {T}{table}").where("Principal = 'nem_readers' AND ActionType = 'SELECT'").collect()
    print(f"{table:18} {'can read' if rows else 'no access'}")
