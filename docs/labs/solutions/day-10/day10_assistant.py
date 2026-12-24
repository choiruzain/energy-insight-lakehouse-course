# Databricks notebook source
# Day 10: ask the assistant one question and check its sources.

# COMMAND ----------
# MAGIC %pip install openai==3.76.1

# COMMAND ----------
# MAGIC %run ./day10_tools

# COMMAND ----------
# Check each source before asking the assistant.
print(run_sql("""
SELECT * FROM workspace.grid.gold_daily_nem
WHERE region = 'VIC1' AND market_day = DATE '2025-06-12'
"""))
print(search_documents("12 June 2025 high prices all regions"))

# COMMAND ----------
question = "Why did Victoria's electricity price hit $17,500/MWh on 12 June 2025?"
result = ask(question)
answer = result["answer"]
print(answer)
for step in result["steps"]:
    print(step["tool"], step["query"])
sources = citations(answer)
print(sources)
assert sources["pages"] and sources["tables"], "Check both sources"
