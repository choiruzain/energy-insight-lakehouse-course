# Day 2 · Bronze ingestion with Auto Loader

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-17. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Bronze ingestion with Auto Loader. By the end of the day you have: **Bronze table and Delta history screenshot**.

## Skills this proves
- **Auto Loader**
- **Delta Lake**
- **Batch and incremental ingestion**

## Builds on what you know
If you've stored files in object storage (Amazon S3, Azure Blob): Auto Loader watches a volume like a bucket and loads only the new files.

## Before you start
- Day 0 and Day 1 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Download 12 months of price and demand for the five NEM regions into the `raw` volume

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/01-download-12-months-of.png`

### 2. Write the Auto Loader ingestion into a Bronze Delta table with file name and load time columns

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/02-write-the-auto-loader.png`

### 3. Run it twice and show the second run loads zero new files

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/03-run-it-twice-and.png`

### 4. Show Delta history and query an older version (time travel)

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/04-show-delta-history-and.png`

### 5. Commit the ingestion code and a test for the schema

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/05-commit-the-ingestion-code.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-02/06-fill-proof-link-built.png`

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. On the VM, write a small Delta table with delta-spark, change it, then use DESCRIBE HISTORY and time travel. Delta Lake is an open format, not only a Databricks feature.

### 7. Close the day
1. Put your screenshots in `notes/day-02/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-02/notes.md`: what surprised you, what went wrong and how you fixed it.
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
