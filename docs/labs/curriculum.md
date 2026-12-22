# 14-day AI Data Engineer sprint: curriculum

Generated from `sprint/days.json` by `python -m sprint_kit curriculum`. Do not edit by hand.

## What you'll be able to do

By the end of the course:

| You can | Taught on |
|---|---|
| Run Spark on your own cloud VM (IaaS) and in Databricks (PaaS), and explain the difference | Days 0, 1 |
| Build a Databricks lakehouse that loads only new files | Days 1-3 |
| Check data quality, so no row disappears without a reason | Days 1, 3 |
| Design tables for analysis, speed up a query and build a dashboard | Day 4 |
| Schedule a pipeline, get an alert when it fails and spot missing data | Day 4 |
| Control who can see data, and trace where it came from | Day 5 |
| Test and deploy a pipeline automatically | Day 6 |
| Prepare documents for AI, and search them by meaning | Days 8, 9 |
| Build an AI assistant that uses tables and documents, and shows its sources | Day 10 |
| Create and delete an Azure data platform with Terraform, and watch the cost | Days 11, 12 |
| Train a small machine learning model, and compare it fairly with a simple guess | Day 13 |
| Explain your work clearly to other people | Days 7, 13, 14 |

## Day 1 · 16 Dec · Databricks workspace and Unity Catalog basics

**Skills:** Databricks, Unity Catalog, PySpark  
**Bridge:** If you've used a cloud project or account: it holds your VMs and storage. A Databricks workspace and a Unity Catalog volume play the same role for data.  
**Proof:** Notebook on GitHub and the AER match (15)

**On your own server (optional):** Run the project's local Spark pipeline on your Day 0 VM with the same three months of data. It must also find 15 half-hours above $5,000: same Spark code, managed versus self-managed.

- [ ] Sign up for Databricks Free Edition
- [ ] Create schema `grid` and volume `raw` in Unity Catalog
- [ ] Run the connectivity test and choose data route A or B
- [ ] Load three months of AEMO price and demand data for Victoria into the volume
- [ ] Build Bronze, Silver and Gold tables in a notebook, with no rows lost
- [ ] Confirm 15 half-hours above $5,000 in Victoria, April to June 2025
- [ ] Save the notebook to GitHub and fill proof link, built and learned

## Day 2 · 17 Dec · Bronze ingestion with Auto Loader

**Skills:** Auto Loader, Delta Lake, Batch and incremental ingestion  
**Bridge:** If you've stored files in object storage (Amazon S3, Azure Blob): Auto Loader watches a volume like a bucket and loads only the new files.  
**Proof:** Bronze table and Delta history screenshot

**On your own server (optional):** On the VM, write a small Delta table with delta-spark, change it, then use DESCRIBE HISTORY and time travel. Delta Lake is an open format, not only a Databricks feature.

- [ ] Download 12 months of price and demand for the five NEM regions into the `raw` volume
- [ ] Write the Auto Loader ingestion into a Bronze Delta table with file name and load time columns
- [ ] Run it twice and show the second run loads zero new files
- [ ] Show Delta history and query an older version (time travel)
- [ ] Commit the ingestion code and a test for the schema
- [ ] Fill proof link, built and learned

## Day 3 · 18 Dec · Silver and Gold with data quality rules

**Skills:** Lakeflow Declarative Pipelines, Data quality, PySpark, SQL  
**Bridge:** If you've put rules on database columns (NOT NULL, CHECK): pipeline expectations are rules that count, drop or stop bad rows.  
**Proof:** Pipeline graph with data quality metrics

- [ ] Build a Lakeflow Declarative Pipeline: Bronze to Silver to Gold
- [ ] Add expectations for missing values, duplicates, bad dates and price range
- [ ] Keep rejected rows in their own table with the reason
- [ ] Use MERGE so re-running the pipeline does not duplicate rows
- [ ] Screenshot the pipeline graph with quality metrics
- [ ] Fill proof link, built and learned

## Day 4 · 19 Dec · Gold model, dashboard and scheduled job

**Skills:** Data modelling, Advanced SQL, Databricks SQL, Jobs, Monitoring  
**Bridge:** If you've run code on a schedule with serverless functions (AWS Lambda, Azure Functions): a Databricks Job runs the whole pipeline on a schedule.  
**Proof:** Dashboard screenshot

**On your own server (optional):** Schedule the same pipeline script on the VM with cron, and compare it with the Databricks Job: what does the managed scheduler do for you (retries, history, alerts)?

- [ ] Design Gold tables: daily price by region, peak demand, price spikes
- [ ] Apply liquid clustering or OPTIMIZE and compare a query before and after
- [ ] Build a Databricks SQL dashboard with three charts
- [ ] Schedule the pipeline as a Job (paused outside demo windows)
- [ ] Monitor the Job: send an alert when it fails, and check that no day of data is missing
- [ ] Fill proof link, built and learned

## Day 5 · 20 Dec · Governance in Unity Catalog

**Skills:** Data governance, Data lineage, Data security  
**Bridge:** If you've used cloud identity and access (IAM roles, user pools): Unity Catalog grants decide who can read which table.  
**Proof:** Lineage graph screenshot

- [ ] Add table and column comments to Silver and Gold
- [ ] Tag columns (for example `source=AEMO`, `pii=false`)
- [ ] Create a reader group and grant it SELECT on Gold only
- [ ] Show the lineage graph from raw file to Gold table
- [ ] Fill proof link, built and learned

## Day 6 · 21 Dec · Asset Bundle and CI/CD

**Skills:** CI/CD, GitHub Actions, DataOps, Databricks Asset Bundles  
**Bridge:** If you've used configuration as code and Git: an Asset Bundle describes jobs and pipelines as code, and CI deploys it.  
**Proof:** Green GitHub Actions run

**On your own server (optional):** Pull the repository on the VM and run pytest there: the same tests pass on your laptop, in GitHub Actions and on your own server.

- [ ] Create a Databricks Asset Bundle for the pipeline and job
- [ ] Validate and deploy it with the Databricks CLI
- [ ] Store the Databricks token as a GitHub secret
- [ ] Extend GitHub Actions: run pytest, then deploy the bundle on main
- [ ] Screenshot the green Actions run
- [ ] Fill proof link, built and learned

## Day 7 · 22 Dec · Buffer and public polish

**Skills:** Technical communication  
**Bridge:** No new topic: finish anything left from days 1-6.  
**Proof:** README on GitHub

- [ ] Finish any unticked task from days 1-6
- [ ] Update README: status, how to run on Databricks, screenshots
- [ ] Update the architecture diagram to what is actually built
- [ ] Fill proof link, built and learned

## Day 8 · 23 Dec · Azure account, Azure OpenAI and document chunks

**Skills:** Azure, Azure OpenAI, Embeddings, Unstructured data  
**Bridge:** If you've used a cloud portal and resource groups: today adds Azure OpenAI model deployments.  
**Proof:** Chunks table with embeddings screenshot

- [ ] Account check: can this subscription create a resource group, Key Vault and Azure OpenAI?
- [ ] Set budget alerts at US$50, US$100 and US$150
- [ ] Deploy a chat model and an embedding model in Azure OpenAI
- [ ] Parse and chunk the AER spike report and AEMO procedures into a Delta table
- [ ] Embed the chunks and store the vectors
- [ ] Fill proof link, built and learned

## Day 9 · 24 Dec · Azure AI Search index and retrieval

**Skills:** Azure AI Search, Vector databases, RAG, REST APIs  
**Bridge:** If you've called a REST API: Azure AI Search is a REST service you send documents and queries to.  
**Proof:** Search results screenshot

- [ ] Create an Azure AI Search service (free tier)
- [ ] Create an index with text, vector and source fields
- [ ] Load the chunks and vectors
- [ ] Compare keyword, vector and hybrid search on five questions
- [ ] Fill proof link, built and learned

## Day 10 · 25 Dec · Assistant with tools and citations

**Skills:** RAG, Agentic AI, LLMs, MLflow  
**Bridge:** If you've built a REST API: this one answers questions by calling tools instead of reading a database directly.  
**Proof:** Demo answer with citations

- [ ] Write two tools: search documents, and run SQL on Gold tables
- [ ] Build the assistant loop with tool calling; every answer cites its sources
- [ ] Answer the demo question about 12 June 2025
- [ ] Run a 10-question set and log the results in MLflow
- [ ] Fill proof link, built and learned

## Day 11 · 26 Dec · Terraform builds the Azure platform

**Skills:** Terraform, Azure Data Lake, Key Vault, Security  
**Bridge:** If you've written infrastructure as code (Terraform, Pulumi, CloudFormation) or set up a private network: the same ideas, on Azure.  
**Proof:** `terraform apply` output

- [ ] Check the vCPU quota for Azure Databricks
- [ ] Write Terraform for resource group, ADLS Gen2, Key Vault, Data Factory and Azure Databricks
- [ ] Run `terraform plan` and `terraform apply`
- [ ] Store secrets in Key Vault, not in code
- [ ] Fill proof link, built and learned

## Day 12 · 27 Dec · Data Factory runs the pipeline on Azure Databricks

**Skills:** Azure Data Factory, Azure Databricks, Cost control  
**Bridge:** If you've combined storage, compute and triggers in the cloud: Data Factory moves the files and starts the job.  
**Proof:** Data Factory run and destroy output

**On your own server (optional):** Compare your free 1 GB VM with the Azure Databricks cluster VMs you paid for by the hour: speed, effort and cost. When is managed worth paying for?

- [ ] Data Factory copies AEMO files into ADLS
- [ ] Add the Azure target to the Asset Bundle and deploy
- [ ] Data Factory triggers the job on Azure Databricks; check the Gold tables
- [ ] Screenshot the Data Factory run
- [ ] Run `terraform destroy` and check the cost in Cost Management
- [ ] Fill proof link, built and learned

## Day 13 · 28 Dec · Machine learning, README and demo video

**Skills:** Machine learning, MLflow, Technical communication  
**Bridge:** If you've used Python to fit a trend line: a model does the same job, and MLflow keeps a record of each try. Use any time left to finish days 8-12.  
**Proof:** MLflow comparison screenshot and demo video link

- [ ] Finish any unticked task from days 8-12
- [ ] Predict the next day's peak demand from the Gold table, compare it with a simple guess, and log both in MLflow
- [ ] Final README with architecture, setup and costs
- [ ] Record a 3-minute demo video
- [ ] Fill proof link, built and learned

## Day 14 · 29 Dec · Publish and tell the story

**Skills:** Stakeholder communication  
**Bridge:** No new topic: write up what you built.  
**Proof:** Live project page

- [ ] Publish a project page for your lakehouse with GitHub Pages
- [ ] Write one short story per day: the problem, what you did, the result
- [ ] Fill proof link, built and learned
