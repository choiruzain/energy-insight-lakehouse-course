# Databricks notebook source
# Day 10: score the assistant on 10 questions and log the run in MLflow.

# COMMAND ----------
# MAGIC %pip install openai==3.76.1

# COMMAND ----------
# MAGIC %run ./day10_tools

# COMMAND ----------
from time import perf_counter

import mlflow
import pandas as pd

user = spark.sql("SELECT current_user()").first()[0]
mlflow.set_experiment(f"/Users/{user}/lakehouse/day10_assistant")

# COMMAND ----------
QUESTIONS = [
    {"question": "Why did Victoria's electricity price hit $17,500/MWh on "
                 "12 June 2025?", "expect": "both"},
    {"question": "What was the highest price in each region on 12 June 2025?",
     "expect": "sql"},
    {"question": "How many half-hours above $5,000/MWh did each region have "
                 "in June 2025?", "expect": "sql"},
    {"question": "Which month had the highest average price in NSW?",
     "expect": "sql"},
    {"question": "What role did low wind play in the June 2025 high prices?",
     "expect": "docs"},
    {"question": "How did rebidding contribute to high prices on 12 June 2025?",
     "expect": "docs"},
    {"question": "Which baseload units were on outage during the June 2025 "
                 "high price events?", "expect": "docs"},
    {"question": "What happened to prices in Victoria on 26 June 2025, and why?",
     "expect": "both"},
    {"question": "Was Victoria's peak demand on 12 June 2025 high compared "
                 "with the rest of June 2025?", "expect": "sql"},
    {"question": "What will the electricity price be in Victoria tomorrow?",
     "expect": "none"},
]

# COMMAND ----------
required = {"sql": {"run_sql"}, "docs": {"search_documents"},
            "both": {"run_sql", "search_documents"}}
assert QUESTIONS
rows = []
for item in QUESTIONS:
    start = perf_counter()
    try:
        result = ask(item["question"])
    except Exception as error:
        result = {"answer": f"Error: {safe_error(error)}", "steps": [],
                  "tokens": 0, "unresolved": ""}
    seconds = perf_counter() - start
    answer = result["answer"]
    steps = result["steps"]
    used = {step["tool"] for step in steps}
    expect = item["expect"]
    error = answer.startswith("Error:")
    has_source = any(citations(answer).values())
    # A tag is only honest if that table was really queried.
    grounded = not unqueried_tables(answer, steps) and not error
    # "none": the honest answer cites nothing; other kinds need their tools.
    if expect == "none":
        right = not has_source and not error
    else:
        right = required[expect] <= used and not error
    rows.append({
        **item, "answer": answer, "tools": ", ".join(sorted(used)),
        "right_tool": right, "grounded": grounded,
        "cited": (has_source or expect == "none") and not error,
        "unresolved": bool(result["unresolved"]),
        "failed_calls": sum(s["output"].startswith("Error:") for s in steps),
        "seconds": seconds, "tokens": result["tokens"], "error": error,
    })

# COMMAND ----------
assert rows
df = pd.DataFrame(rows)
metrics = {
    "cited_rate": float(df.cited.mean()),
    "right_tool_rate": float(df.right_tool.mean()),
    "grounded_rate": float(df.grounded.mean()),
    "avg_seconds": float(df.seconds.mean()),
    "total_tokens": int(df.tokens.sum()),
    "errors": int(df.error.sum()),
    "failed_calls": int(df.failed_calls.sum()),
}
with mlflow.start_run(run_name="gpt-4.1-mini, hybrid k=5"):
    mlflow.log_params({"chat_model": CHAT_MODEL, "embed_model": MODEL,
                       "k": K, "max_steps": 5, "questions": len(QUESTIONS)})
    mlflow.log_metrics(metrics)
    mlflow.log_table(df, "answers.json")

# COMMAND ----------
frame = spark.createDataFrame(rows)
# overwriteSchema: a new score column replaces the old table layout.
frame.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "workspace.grid.assistant_eval")
display(frame)
print(metrics)
