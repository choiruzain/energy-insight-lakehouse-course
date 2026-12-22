# Day 12 · Data Factory runs the pipeline on Azure Databricks

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-27. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Data Factory runs the pipeline on Azure Databricks. By the end of the day you have: **Data Factory run and destroy output**.

## Skills this proves
- **Azure Data Factory**
- **Azure Databricks**
- **Cost control**

## Builds on what you know
If you've combined storage, compute and triggers in the cloud: Data Factory moves the files and starts the job.

## Before you start
- Day 11 finished, and your repository cloned (Day 1, step 0).
- Cost today: see **Clean up and cost**: Azure is not free.

## Steps

### 1. Data Factory copies AEMO files into ADLS

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/01-data-factory-copies-aemo.png`

### 2. Add the Azure target to the Asset Bundle and deploy

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/02-add-the-azure-target.png`

### 3. Data Factory triggers the job on Azure Databricks; check the Gold tables

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/03-data-factory-triggers-the.png`

### 4. Screenshot the Data Factory run

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/04-screenshot-the-data-factory.png`

### 5. Run `terraform destroy` and check the cost in Cost Management

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/05-run-terraform-destroy-and.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-12/06-fill-proof-link-built.png`

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. Compare your free 1 GB VM with the Azure Databricks cluster VMs you paid for by the hour: speed, effort and cost. When is managed worth paying for?

### 7. Close the day
1. Put your screenshots in `notes/day-12/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-12/notes.md`: what surprised you, what went wrong and how you fixed it.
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
