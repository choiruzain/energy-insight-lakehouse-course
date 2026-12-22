# Day 5 · Governance in Unity Catalog

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-20. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Governance in Unity Catalog. By the end of the day you have: **Lineage graph screenshot**.

## Skills this proves
- **Data governance**
- **Data lineage**
- **Data security**

## Builds on what you know
If you've used cloud identity and access (IAM roles, user pools): Unity Catalog grants decide who can read which table.

## Before you start
- Day 4 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Add table and column comments to Silver and Gold

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-05/01-add-table-and-column.png`

### 2. Tag columns (for example `source=AEMO`, `pii=false`)

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-05/02-tag-columns-for-example.png`

### 3. Create a reader group and grant it SELECT on Gold only

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-05/03-create-a-reader-group.png`

### 4. Show the lineage graph from raw file to Gold table

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-05/04-show-the-lineage-graph.png`

### 5. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-05/05-fill-proof-link-built.png`

### 6. Close the day
1. Put your screenshots in `notes/day-05/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-05/notes.md`: what surprised you, what went wrong and how you fixed it.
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
