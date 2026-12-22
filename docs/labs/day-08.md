# Day 8 · Azure account, Azure OpenAI and document chunks

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-23. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Azure account, Azure OpenAI and document chunks. By the end of the day you have: **Chunks table with embeddings screenshot**.

## Skills this proves
- **Azure**
- **Azure OpenAI**
- **Embeddings**
- **Unstructured data**

## Builds on what you know
If you've used a cloud portal and resource groups: today adds Azure OpenAI model deployments.

## Before you start
- Day 7 finished, and your repository cloned (Day 1, step 0).
- Cost today: see **Clean up and cost**: Azure is not free.

## Steps

### 1. Account check: can this subscription create a resource group, Key Vault and Azure OpenAI?

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/01-account-check-can-this.png`

### 2. Set budget alerts at US$50, US$100 and US$150

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/02-set-budget-alerts-at.png`

### 3. Deploy a chat model and an embedding model in Azure OpenAI

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/03-deploy-a-chat-model.png`

### 4. Parse and chunk the AER spike report and AEMO procedures into a Delta table

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/04-parse-and-chunk-the.png`

### 5. Embed the chunks and store the vectors

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/05-embed-the-chunks-and.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-08/06-fill-proof-link-built.png`

### 7. Close the day
1. Put your screenshots in `notes/day-08/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-08/notes.md`: what surprised you, what went wrong and how you fixed it.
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
