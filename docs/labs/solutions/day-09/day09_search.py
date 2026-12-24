# Databricks notebook source
# Day 9: compare the top three matches for each search method.

# COMMAND ----------
# MAGIC %pip install openai==3.76.1

# COMMAND ----------
import os
import sys

import requests
from openai import OpenAI

sys.path.append(os.path.abspath("../src"))
from energy_insight.search import API_VERSION, DIMENSIONS, INDEX, search_body

endpoint = dbutils.secrets.get("azure-openai", "endpoint")
client = OpenAI(base_url=endpoint.rstrip("/") + "/openai/v1/",
                api_key=dbutils.secrets.get("azure-openai", "key"))
MODEL = "text-embedding-3-large"
search = dbutils.secrets.get("azure-search", "endpoint").rstrip("/")
url = f"{search}/indexes/{INDEX}/docs/search"
headers = {"api-key": dbutils.secrets.get("azure-search", "key")}
TABLE = "workspace.grid.search_compare"

# COMMAND ----------
QUESTIONS = [
    "Why did prices exceed $5,000/MWh in Victoria in June 2025?",
    "Which regions had the most high-price intervals from April to June 2025?",
    "What role did gas prices play in the price spikes?",
    "How did rebidding or generator behaviour contribute?",
    "What does the AER have to report and when?",
]

# COMMAND ----------
# Reuse each question vector for both vector and hybrid search.
assert QUESTIONS and all(q.strip() for q in QUESTIONS), "Supply questions"
rows = []
for question in QUESTIONS:
    reply = client.embeddings.create(
        model=MODEL, input=[question], dimensions=DIMENSIONS
    )
    vector = reply.data[0].embedding
    for mode in ("keyword", "vector", "hybrid"):
        body = search_body(mode, question, vector, k=3)
        response = requests.post(url, headers=headers, json=body,
                                 params={"api-version": API_VERSION},
                                 timeout=60)
        response.raise_for_status()
        for rank, hit in enumerate(response.json()["value"], start=1):
            rows.append((question, mode, rank, hit["chunk_id"], hit["page"],
                         hit["@search.score"], hit["text"][:160]))

# COMMAND ----------
# Save the evidence for each match.
assert rows, "No matches found. Check day09_index first"
schema = ("question STRING, mode STRING, rank INT, chunk_id STRING, "
          "page INT, score DOUBLE, preview STRING")
spark.createDataFrame(rows, schema).write.mode("overwrite").saveAsTable(TABLE)

# COMMAND ----------
# Compare pages in rank order. Scores use different scales across modes.
display(spark.sql(f"""
SELECT question, mode,
       transform(sort_array(collect_list(struct(rank, page))), x -> x.page)
         AS pages
FROM {TABLE}
GROUP BY question, mode
ORDER BY question, mode
"""))
