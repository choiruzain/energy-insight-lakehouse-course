# Databricks notebook source
# Day 9: put the Day 8 chunks and vectors in Azure AI Search.

# COMMAND ----------
import os
import sys
import time

import requests

sys.path.append(os.path.abspath("../src"))
from energy_insight.search import (
    API_VERSION, INDEX, batches, index_definition, to_documents,
)

endpoint = dbutils.secrets.get("azure-search", "endpoint").rstrip("/")
url = f"{endpoint}/indexes/{INDEX}"
headers = {"api-key": dbutils.secrets.get("azure-search", "key")}
params = {"api-version": API_VERSION}

# COMMAND ----------
# Check that every chunk has exactly one vector before changing the index.
chunks = spark.table("workspace.grid.doc_chunks")
vectors = spark.table("workspace.grid.doc_vectors")
count = chunks.count()
rows = chunks.join(vectors, "chunk_id", "left").collect()
assert rows, "Run day08_chunks first"
assert len(rows) == count == len({r.chunk_id for r in rows}), "Duplicate IDs"
documents = to_documents(r.asDict() for r in rows)

# COMMAND ----------
# Create or update the index with the same name on each run.
reply = requests.put(url, headers=headers, params=params,
                     json=index_definition(), timeout=60)
reply.raise_for_status()

# COMMAND ----------
# A batch can succeed for some documents and fail for others.
for batch in batches(documents):
    reply = requests.post(f"{url}/docs/index", headers=headers,
                          params=params, json={"value": batch}, timeout=60)
    reply.raise_for_status()
    results = reply.json()["value"]
    if len(results) != len(batch) or not all(
        result["status"] is True for result in results
    ):
        raise RuntimeError("Azure did not index every document in the batch")

# COMMAND ----------
# Check it worked. Allow a few seconds for the count to catch up.
for attempt in range(6):
    if attempt:
        time.sleep(2)
    reply = requests.get(f"{url}/docs/$count", headers=headers,
                         params=params, timeout=30)
    reply.raise_for_status()
    indexed = int(reply.text)
    if indexed == count:
        break
print("Chunks:", count, "Indexed:", indexed)
assert indexed == count, "Check for missing or old documents in the index"
