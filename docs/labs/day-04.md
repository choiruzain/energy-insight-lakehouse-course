# Day 4 · Gold model, dashboard and scheduled job

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-19. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Gold model, dashboard and scheduled job. By the end of the day you have: **Dashboard screenshot and LinkedIn post 1**.

## Skills this proves
- **Data modelling**
- **Advanced SQL**
- **Databricks SQL**
- **Jobs**

## Builds on what you know
If you've run code on a schedule with serverless functions (AWS Lambda, Azure Functions): a Databricks Job runs the whole pipeline on a schedule.

## Before you start
- Day 3 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Design Gold tables: daily price by region, peak demand, price spikes

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/01-design-gold-tables-daily.png`

### 2. Apply liquid clustering or OPTIMIZE and compare a query before and after

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/02-apply-liquid-clustering-or.png`

### 3. Build a Databricks SQL dashboard with three charts

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/03-build-a-databricks-sql.png`

### 4. Schedule the pipeline as a Job (paused outside demo windows)

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/04-schedule-the-pipeline-as.png`

### 5. Draft LinkedIn milestone post 1

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/05-draft-linkedin-milestone-post.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then a **Check it worked** line.*

> Screenshot: `img/day-04/06-fill-proof-link-built.png`

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. Schedule the same pipeline script on the VM with cron, and compare it with the Databricks Job: what does the managed scheduler do for you (retries, history, alerts)?

### 7. Close the day
1. Put your screenshots in `notes/day-04/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-04/notes.md`: what surprised you, what went wrong and how you fixed it.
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
