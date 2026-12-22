# Day 9 · Azure AI Search index and retrieval

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-24. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Azure AI Search index and retrieval. By the end of the day you have: **Search results screenshot**.

## Skills this proves
- **Azure AI Search**
- **Vector databases**
- **RAG**
- **REST APIs**

## Builds on what you know
If you've called a REST API: Azure AI Search is a REST service you send documents and queries to.

## Before you start
- Day 8 finished, and your repository cloned (Day 1, step 0).
- Cost today: see **Clean up and cost**: Azure is not free.

## Steps

### 1. Create an Azure AI Search service (free tier)

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-09/01-create-an-azure-ai.png`

### 2. Create an index with text, vector and source fields

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-09/02-create-an-index-with.png`

### 3. Load the chunks and vectors

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-09/03-load-the-chunks-and.png`

### 4. Compare keyword, vector and hybrid search on five questions

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-09/04-compare-keyword-vector-and.png`

### 5. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-09/05-fill-proof-link-built.png`

### 6. Close the day
1. Put your screenshots in `notes/day-09/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-09/notes.md`: what surprised you, what went wrong and how you fixed it.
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
