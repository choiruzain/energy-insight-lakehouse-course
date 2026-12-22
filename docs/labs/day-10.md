# Day 10 · Assistant with tools and citations

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-25. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Assistant with tools and citations. By the end of the day you have: **Demo answer with citations and LinkedIn post 3**.

## Skills this proves
- **RAG**
- **Agentic AI**
- **LLMs**
- **MLflow**

## Builds on what you know
If you've built a REST API: this one answers questions by calling tools instead of reading a database directly.

## Before you start
- Day 9 finished, and your repository cloned (Day 1, step 0).
- Cost today: see **Clean up and cost**: Azure is not free.

## Steps

### 1. Write two tools: search documents, and run SQL on Gold tables

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/01-write-two-tools-search.png`

### 2. Build the assistant loop with tool calling; every answer cites its sources

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/02-build-the-assistant-loop.png`

### 3. Answer the demo question about 12 June 2025

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/03-answer-the-demo-question.png`

### 4. Run a 10-question set and log the results in MLflow

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/04-run-a-10-question.png`

### 5. Draft LinkedIn milestone post 3

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/05-draft-linkedin-milestone-post.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-10/06-fill-proof-link-built.png`

### 7. Close the day
1. Put your screenshots in `notes/day-10/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-10/notes.md`: what surprised you, what went wrong and how you fixed it.
3. Close today's Issue with:

```
Proof: <link>
Built: <1-2 lines>
Learned: <3-5 sentences in your own words>
```

## Clean up and cost
- **Azure charges money.** Before you stop: delete today's resource group, or run `terraform destroy` once Terraform manages it.
- Check **Cost Management** in the Azure portal; your budget alert should be set from Day 8.

## What I learned
*(Write this yourself at the end of the day: 3–5 sentences.)*

## Check your understanding
*(One question, with a good answer from today's work, is added when the day is written.)*
