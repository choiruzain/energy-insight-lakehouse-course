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

# COMMAND ----------
# MAGIC %md
# MAGIC ## Keep or delete Azure?
# MAGIC
# MAGIC Left unused, your Azure resources cost almost nothing:
# MAGIC
# MAGIC | Resource | Cost when not in use |
# MAGIC |---|---|
# MAGIC | Azure OpenAI (`gpt-4.1-mini`, embeddings) | **$0**. You pay per token, only when a notebook calls it. A full run of `day10_eval` costs a few cents at most. |
# MAGIC | AI Search, Free tier | **$0**, always |
# MAGIC | The resource group `rg-lakehouse` | **$0** |
# MAGIC
# MAGIC **Keep it while you still want to test**, for example to re-run this demo or `day10_eval` for a presentation. Rebuilding it later means new keys, a new index and new checks.
# MAGIC
# MAGIC **Delete it before your free credit ends**, about 30 days after you signed up for Azure. Delete it sooner if you've finished. The Day 10 sheet shows how.
# MAGIC
# MAGIC Three things to watch:
# MAGIC 1. **Keys.** They live only in Databricks secret scopes, never in Git. A leaked key is the one way someone else could spend your credit. Your Day 8 budget alert would warn you.
# MAGIC 2. **Cost Management.** Azure shows charges about a day late. Check it the day after you run the notebooks.
# MAGIC 3. **The Free search service.** Azure may remove one that sits unused for a long time. If yours is gone, create it again (Day 9, step 1) and run `day09_index` again.
