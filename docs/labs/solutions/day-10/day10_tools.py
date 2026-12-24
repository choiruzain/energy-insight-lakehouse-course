# Databricks notebook source
# Day 10: shared setup and the two tools. Other notebooks run this with %run.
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
CHAT_MODEL = "gpt-4.1-mini"
K = 5

# COMMAND ----------
import importlib

import energy_insight.assistant

# Load your latest edits to src: Databricks keeps old modules loaded.
importlib.reload(energy_insight.assistant)
from energy_insight.assistant import (
    ALLOWED_TABLES, check_sql, citations, format_hits, format_rows, run_assistant,
    safe_error, unqueried_tables,
)


def search_documents(query):
    reply = client.embeddings.create(
        model=MODEL, input=[query], dimensions=DIMENSIONS
    )
    vector = reply.data[0].embedding
    body = search_body("hybrid", query, vector, k=K)
    response = requests.post(url, headers=headers, json=body,
                             params={"api-version": API_VERSION}, timeout=60)
    response.raise_for_status()
    return format_hits(response.json()["value"])


def run_sql(query):
    frame = spark.sql(check_sql(query))
    # Name the tables, so the model knows what to cite.
    names = sorted({t.split(".")[-1] for t in ALLOWED_TABLES if t in query.lower()})
    cite = " ".join(f"[table: {name}]" for name in names)
    return f"Source: {cite}\n" + format_rows(frame.columns, frame.collect())


TOOL_FUNCTIONS = {"search_documents": search_documents, "run_sql": run_sql}


def ask(question):
    return run_assistant(client, CHAT_MODEL, question, TOOL_FUNCTIONS)
