# Day 3 · Silver and Gold with data quality rules

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-18. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Silver and Gold with data quality rules. By the end of the day you have: **Pipeline graph with data quality metrics**.

## Skills this proves
- **Lakeflow Declarative Pipelines**
- **Data quality**
- **PySpark**
- **SQL**

## Builds on what you know
If you've put rules on database columns (NOT NULL, CHECK): pipeline expectations are rules that count, drop or stop bad rows.

## Before you start
- Day 2 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Build a Lakeflow Declarative Pipeline: Bronze to Silver to Gold

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/01-build-a-lakeflow-declarative.png`

### 2. Add expectations for missing values, duplicates, bad dates and price range

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/02-add-expectations-for-missing.png`

### 3. Keep rejected rows in their own table with the reason

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/03-keep-rejected-rows-in.png`

### 4. Use MERGE so re-running the pipeline does not duplicate rows

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/04-use-merge-so-re.png`

### 5. Screenshot the pipeline graph with quality metrics

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/05-screenshot-the-pipeline-graph.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-03/06-fill-proof-link-built.png`

### 7. Close the day
1. Put your screenshots in `notes/day-03/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-03/notes.md`: what surprised you, what went wrong and how you fixed it.
3. Close today's Issue with:

```
Proof: <link>
Built: <1-2 lines>
Learned: <3-5 sentences in your own words>
```

## Clean up and cost
- Databricks Free Edition: **$0**. Serverless compute stops by itself when idle.

## What I learned
*(Write this yourself at the end of the day: 3–5 sentences.)*

## Check your understanding
*(One question, with a good answer from today's work, is added when the day is written.)*
