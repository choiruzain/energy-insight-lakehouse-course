# Databricks notebook source
# Day 8: turn each chunk into a vector with an Azure OpenAI embedding model.
# The key and endpoint come from a Databricks secret scope, never from this file.

# COMMAND ----------
# MAGIC %pip install openai==3.76.1

# COMMAND ----------
from openai import OpenAI

endpoint = dbutils.secrets.get("azure-openai", "endpoint")  # the Endpoint from Keys and Endpoint (step 4)
client = OpenAI(base_url=endpoint.rstrip("/") + "/openai/v1/",
                api_key=dbutils.secrets.get("azure-openai", "key"))
MODEL = "text-embedding-3-large"  # your deployment name in Azure AI Foundry
DIMENSIONS = 1536  # shorter vectors: smaller to store and search, still accurate
CHUNKS = "workspace.grid.doc_chunks"
VECTORS = "workspace.grid.doc_vectors"

# COMMAND ----------
# Embed 16 chunks per request; a few dozen chunks cost a fraction of a cent
chunks = spark.table(CHUNKS).select("chunk_id", "text").orderBy("chunk_id").collect()
assert chunks, "The chunks table is empty: run day08_chunks first"
rows = []
for i in range(0, len(chunks), 16):
    batch = chunks[i:i + 16]
    reply = client.embeddings.create(model=MODEL, input=[c.text for c in batch], dimensions=DIMENSIONS)
    assert len(reply.data) == len(batch), "Azure returned fewer vectors than chunks sent"
    vectors = sorted(reply.data, key=lambda d: d.index)  # match each vector to its chunk by position
    rows += [(c.chunk_id, d.embedding, MODEL) for c, d in zip(batch, vectors)]
print(len(rows), "vectors of", len(rows[0][1]), "numbers each")

# COMMAND ----------
(spark.createDataFrame(rows, "chunk_id STRING, embedding ARRAY<FLOAT>, model STRING")
 .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(VECTORS))

# COMMAND ----------
# Check it worked: one vector for every chunk, all the same length (1536)
display(spark.sql(f"""
SELECT count(*) AS vectors, min(size(embedding)) AS shortest, max(size(embedding)) AS longest,
       (SELECT count(*) FROM {CHUNKS}) AS chunks
FROM {VECTORS}"""))
