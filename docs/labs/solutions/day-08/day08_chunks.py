# Databricks notebook source
# Day 8: turn the regulator's PDF reports into a table of text chunks.
# Keep `src/` next to `notebooks/` in your workspace: the Day 8 sheet, step 5d, uploads both.

# COMMAND ----------
# MAGIC %pip install pypdf==7.4.2

# COMMAND ----------
import os
import sys

sys.path.append(os.path.abspath("../src"))
from energy_insight.chunking import chunk_pages
from pypdf import PdfReader

DOCS = "/Volumes/workspace/grid/raw/docs"
TABLE = "workspace.grid.doc_chunks"

# COMMAND ----------
# Read every PDF in the docs folder, page by page, and split each page into chunks
rows = []
for f in sorted(os.listdir(DOCS)):
    if f.lower().endswith(".pdf"):
        pages = [p.extract_text() or "" for p in PdfReader(f"{DOCS}/{f}").pages]
        rows += chunk_pages(pages, source=f)
print(len(rows), "chunks")
assert rows, f"No text found: put the PDF reports in {DOCS} first"

# COMMAND ----------
# Save them as a Delta table; a re-run replaces the table, so it never doubles
(spark.createDataFrame(rows, "chunk_id STRING, source STRING, page INT, chunk INT, text STRING")
 .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(TABLE))
spark.sql(f"COMMENT ON TABLE {TABLE} IS 'Text chunks from public AER reports, one row per chunk, for the document assistant'")

# COMMAND ----------
# Check it worked: chunks per file, the longest chunk, and no repeated ids
display(spark.sql(f"""
SELECT source, count(*) AS chunks, max(page) AS pages, max(length(text)) AS longest,
       count(DISTINCT chunk_id) = count(*) AS ids_unique
FROM {TABLE} GROUP BY source ORDER BY source"""))
