# Day 6 · Asset Bundle and CI/CD

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-21. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Asset Bundle and CI/CD. By the end of the day you have: **Green GitHub Actions run**.

## Skills this proves
- **CI/CD**
- **GitHub Actions**
- **DataOps**
- **Databricks Asset Bundles**

## Builds on what you know
If you've used configuration as code and Git: an Asset Bundle describes jobs and pipelines as code, and CI deploys it.

## Before you start
- Day 5 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Create a Databricks Asset Bundle for the pipeline and job

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/01-create-a-databricks-asset.png`

### 2. Validate and deploy it with the Databricks CLI

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/02-validate-and-deploy-it.png`

### 3. Store the Databricks token as a GitHub secret

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/03-store-the-databricks-token.png`

### 4. Extend GitHub Actions: run pytest, then deploy the bundle on main

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/04-extend-github-actions-run.png`

### 5. Screenshot the green Actions run

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/05-screenshot-the-green-actions.png`

### 6. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-06/06-fill-proof-link-built.png`

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. Pull the repository on the VM and run pytest there: the same tests pass on your laptop, in GitHub Actions and on your own server.

### 7. Close the day
1. Put your screenshots in `notes/day-06/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-06/notes.md`: what surprised you, what went wrong and how you fixed it.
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
