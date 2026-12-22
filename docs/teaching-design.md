# How this course is designed

The course teaches data engineering by building one real system, a lakehouse that explains electricity price spikes in Victoria, Australia, one day at a time. This page explains the teaching choices behind the lab sheets.

## One case study, start to finish
Every day answers part of the same question: **why did electricity in Victoria reach $17,500 per MWh on 12 June 2025?** Learners use real public data from the Australian Energy Market Operator, and check their result against the regulator's own report (15 half-hours above $5,000 between April and June 2025). A real question with a known answer gives every step a purpose and an honest check.

## The shape of every lab sheet

| Section | What it does | Why |
|---|---|---|
| **Where this fits in the case** | One paragraph linking today to the case study | Learners know why the day matters before they start |
| **Goal** and **Skills this proves** | What they'll have by the end, and the skills it shows | Clear learning outcomes |
| **Builds on what you know** | Compares today's tool with one they may know (S3, IAM, Terraform, cron) | Connects new ideas to prior knowledge |
| **Why** before each step | The reason for the step, in plain words | Understanding, not copying |
| **Check it worked** after each step | A command or screenshot, and exactly what they should see | Learners catch mistakes at once, not hours later |
| Screenshots | Numbered red boxes match the numbered instructions | Learners can follow even when the interface is new to them |
| **Check your understanding** | One question with a model answer | A short check that the idea, not only the clicks, landed |
| **Fill proof link, built and learned** | A GitHub Issue closed with a link, results and reflection | Evidence of learning, and a habit of reflection |

## Skills by day

| Day | Topic | Skills |
|---|---|---|
| 0 | Free Linux server (optional backup) | Cloud VMs, Linux, Spark |
| 1 | Databricks workspace and Unity Catalog basics | Databricks, Unity Catalog, PySpark |
| 2 | Bronze ingestion with Auto Loader | Auto Loader, Delta Lake, incremental ingestion |
| 3 | Silver and Gold with data quality rules | Lakeflow Declarative Pipelines, data quality, PySpark, SQL |
| 4 | Gold model, dashboard and scheduled job | Data modelling, SQL, dashboards, Jobs, monitoring |
| 5 | Governance in Unity Catalog | Data governance, lineage, least-privilege access |
| 6 | Asset Bundle and CI/CD | CI/CD, GitHub Actions, Databricks Asset Bundles |
| 7 | Buffer and public polish | Technical communication |
| 8–14 | Documents and search, an assistant with citations, Terraform on Azure, machine learning, publishing | Embeddings, RAG, agentic AI, infrastructure as code, MLflow |

Days 8 to 14 are outlines until each is built and tested.

## Inclusion
- **$0.** Everything runs on free tiers: Databricks Free Edition, GitHub, and an optional free Linux server.
- **Mac and Windows.** Commands are given for both where they differ. If you find one that only works on a Mac, open a question Issue.
- **Plain English.** Short sentences, one idea per step, every term explained the first time.
- **No hidden steps.** Every command is in its own block with a line saying what it does, and every expected result is written out.
- **Privacy by habit.** Learners are shown how to hide their email, workspace address and keys before anything goes public.

## Working like a professional
Each day ends with a branch, a pull request, tests that run on every push, and a GitHub Issue closed with proof. By Day 6, merging to `main` deploys the pipeline automatically. Learners finish with a public repository that shows what they built and how they checked it.

## How the sheets are made and checked
1. Each day is built for real in Databricks Free Edition, and the screenshots come from those runs.
2. AI tools help draft the structure and wording. A second AI reviewer then checks each sheet against the code and the running system.
3. The author checks the findings before publishing, and the finished sheets say when they were tested.
4. The sheets are read again as a learner would, following every step from Day 0, and the problems found are fixed. See the [changelog](../CHANGELOG.md).

## Questions and feedback
Stuck on a step? Open an Issue with the **Question or stuck on a step** template. It asks for the day, the step, and what you saw.
