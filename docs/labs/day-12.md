# Day 12 · A pipeline as code: Data Factory and a Databricks job

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours.

**Where this fits in the case.** On Day 11 Terraform described the platform. Today it describes the **pipeline** that runs on it, in two steps:
1. **Land:** copy the five AEMO price files for June 2025 into the lake.
2. **Build:** turn them into a daily Gold table.

On Azure, **Data Factory** does the copying and then starts a job on Azure Databricks. You write that pipeline in Terraform and check it with `plan`. Then you run the **same two steps for real** as a Databricks job on Free Edition, created, run and destroyed by Terraform.

**About money.** The Azure version would charge for every Data Factory activity run, and for Azure Databricks compute while the job runs. On a free account, that comes out of your US$200 credit. At work, your company pays. We keep it to `plan`, and at the end you take the **after** screenshot of your credit, to compare with Day 11's **before**.

All steps were checked on 24 December 2026, with Terraform 1.17 and Databricks Free Edition. The Azure steps stop at `plan`.

## Goal
Write a Data Factory pipeline in Terraform, then run the same land-and-build pipeline as a real job, defined in Terraform. By the end of the day you have **a successful job run, a `terraform destroy` output, and your credit before and after**.

## Skills this proves
- **Azure Data Factory**: linked services, datasets, a `ForEach` copy and a Databricks job activity, all written as code.
- **Databricks jobs**: two tasks, where one runs only after the other succeeds, on serverless compute.
- **Terraform**: one tool for both clouds, and a clean `destroy` at the end.
- **Cost control**: proving that the work cost nothing.

## Builds on what you know
If you've used cron, Airflow or GitHub Actions: Data Factory and Databricks jobs are the same idea. Each step has a name, each step can depend on another, and every run is logged. On Day 6 you clicked a job together. Today you write it.

## Before you start
- Day 11 done: `workspace.tf_lab` and its `landing` volume exist, created by Terraform.
- In your terminal, `DATABRICKS_CONFIG_PROFILE` is set (Day 11, step 6). For the Azure plan, you're signed in with `az login` and `ARM_SUBSCRIPTION_ID` is set (Day 11, step 2).
- Cost today: **$0**.

## Steps

### 1. Read the Data Factory pipeline (30 min)

Copy `docs/labs/solutions/day-12/azure/adf_pipeline.tf` from the course repository into `infra/azure/`. It adds five things to the Day 11 platform:

| Resource | What it does |
|---|---|
| `AemoWeb` (linked service) | The AEMO website, read anonymously |
| `Lake` (linked service) | The ADLS storage account, reached with the factory's **managed identity**: no key |
| `AzureJobs` (linked service) | The Azure Databricks workspace, also reached with the managed identity |
| `AemoCsv` and `LandingCsv` (datasets) | The file to read, and where to write it: `landing/aemo/` |
| `LandAndBuild` (pipeline) | A `ForEach` over the five regions copies one file each, then a `DatabricksJob` activity starts the build |

The last activity has `dependsOn ... "Succeeded"`: the build starts only after all five copies have worked. This is the same rule as the Databricks job in step 3.

### 2. Plan it, and stop there (15 min)

```bash
# Plan the Day 11 platform plus the pipeline. This creates nothing
cd infra/azure
terraform fmt -check
terraform validate
terraform plan
```

**Check it worked:** `Success! The configuration is valid.` The plan now also lists the three `azurerm_data_factory_linked_custom_service` resources, the two `azurerm_data_factory_custom_dataset` resources and the `azurerm_data_factory_pipeline`, and ends with `Plan: 14 to add, 0 to change, 0 to destroy.` That's Day 11's 8 plus 6 for the pipeline. As on Day 11, **do not apply**.

```bash
cd ../..
```

**What a live run would cost.** These are the meters Azure charges on; check today's prices with the Azure Pricing Calculator:
- **Data Factory:** each activity run (5 copies, 1 loop, 1 job), plus copy time in data movement hours.
- **Azure Databricks:** compute for the build, from the job start to the job end.
- **Storage:** about 2 MB of files, which is cents a month.

Expect a few cents to a few dollars for one run, and more if compute is left running. That's why the platform is destroyed the same day.

### 3. Write the job in Terraform, on Free Edition (30 min)

From the course repository, copy:
- `docs/labs/solutions/day-12/databricks/job.tf` into `infra/databricks/`;
- `docs/labs/solutions/day-12/day12_land.py` and `day12_build.py` into `notebooks/`.

Read `job.tf`:
- `databricks_notebook` uploads each notebook from your repository to `/Users/<you>/tf_lab/`. The code in Git is the code that runs.
- `databricks_job.tf_land_and_build` has two tasks. `build` has `depends_on { task_key = "land" }`.
- Neither task names a cluster, so both run on **serverless** compute, the only kind Free Edition has.
- `base_parameters = { months = "202506" }`: the month is passed in as a parameter. `day12_land.py` accepts any months, but `day12_build.py` checks its results against known June 2025 numbers, so it stops with an error for any other month.

And the notebooks:
- **`day12_land.py`** downloads the five June files into `/Volumes/workspace/tf_lab/landing/aemo/`. It skips files that are already there, so running it twice is safe.
- **`day12_build.py`** builds `workspace.tf_lab.gold_daily` and checks it: 150 rows (5 regions × 30 days), 288 five-minute readings every day, and Victoria's $17,500 maximum on 12 June. Then it compares the result with your Day 4 table `workspace.grid.gold_daily_nem`.

```bash
# Plan and apply the job (the schema and volume from Day 11 are already there)
cd infra/databricks
terraform plan -out=day12.tfplan
terraform apply day12.tfplan
```

**Check it worked:** `Apply complete! Resources: 3 added, 0 changed, 0 destroyed.` The three new resources are the job and two notebooks. The outputs now include `job_id`.

### 4. Run the job (10 min)

```bash
# Start the job and wait for it to finish (about 1 minute)
databricks jobs run-now $(terraform output -raw job_id)
```

**Check it worked:** the command returns with `"result_state": "SUCCESS"` for both tasks. In Databricks, open **Jobs & Pipelines** → `tf_land_and_build` → the latest run.

![The tf_land_and_build run: land succeeded, then build succeeded, on serverless compute, 150 rows written](img/day-12/12-01-job-run.jpg)

Open the `build` task output. Its last line is `150 of 150 daily maximum prices match`: the job built by Terraform gives the same answer as your Day 4 table.

### 5. Destroy everything (10 min)

**Before you run it:** the schema has `force_destroy = true`, so `destroy` deletes **everything** inside `workspace.tf_lab`, including any table or file you added there by hand. Keep your own work in `workspace.grid`.

```bash
# Remove the job, notebooks, volume (with its files), schema and secret scope
terraform destroy
```

Type `yes` when asked.

**Check it worked:**

```
databricks_job.tf_land_and_build: Destruction complete after 3s
databricks_notebook.land: Destruction complete after 0s
databricks_notebook.build: Destruction complete after 1s
databricks_volume.landing: Destruction complete after 1s
databricks_schema.tf_lab: Destruction complete after 0s
databricks_secret_scope.tf_lab: Destruction complete after 3s

Destroy complete! Resources: 6 destroyed.
```

In **Catalog**, `workspace` no longer shows `tf_lab`. Your Day 1–10 tables in `workspace.grid` are untouched, because Terraform only removes what it created.

```bash
cd ../..
```

On Azure, the same command would remove the whole platform from Day 11. That's the habit that keeps a cloud bill at zero: **destroy the same day you apply**.

### 6. Your credit, after (10 min)

Open **Cost Management + Billing** → your billing account → **Billing** → **Billing profiles** → your profile → **Payment methods** → the **Azure credits** tab, as on Day 11.

![Azure credits after Day 12: still A$301.36 available, 0.00% used](img/day-12/12-02-credit-after.jpg)

Compare it with the Day 11 screenshot:

| | Day 11, before | Day 12, after |
|---|---|---|
| Available balance | A$301.36 | A$301.36 |
| Credit used | 0.00% | 0.00% |

Nothing was spent. `plan` reads your subscription but creates nothing, and the job ran on Databricks Free Edition. Azure adds charges 8–24 hours late, so check this page again tomorrow before you call it final.

**In real life it's different.** A team running this pipeline every day would pay for each Data Factory run and each Databricks job, every day. The habits from these two days are what keep that bill under control:
- read the plan before applying;
- put a cost comment on every resource;
- set a budget alert (Day 8);
- destroy what you don't use.

### 7. The Asset Bundle on Azure (optional, 15 min)

Your Day 6 `databricks.yml` deploys the same job definition to Free Edition. To deploy to the Azure workspace instead, you would add a second **target**:

```yaml
targets:
  azure:
    workspace:
      host: https://<value of: terraform output databricks_workspace_url>
```

Then `databricks bundle deploy -t azure` would deploy the same code to Azure. We don't run it, because there's no Azure workspace. Terraform builds the **platform**, and the bundle deploys the **code**. That's the usual split at work.

### 8. Save to GitHub (10 min)

```bash
git add infra/azure/adf_pipeline.tf infra/databricks/job.tf notebooks/day12_land.py notebooks/day12_build.py
git status --short
git commit -m "Day 12: Data Factory pipeline (plan) and Terraform job (run, then destroyed)"
git push
```

### On your own server (optional, 30 min)

This uses the Day 0 Oracle VM. Run `day12_land.py`'s download loop with plain Python on the VM, timing it with `time`. Compare the effort and cost with a Databricks job: when is a managed scheduler worth paying for?

### 9. Finish the day (10 min)
1. Check each screenshot shows **no** email, job ID, subscription ID or workspace address. Black it out if it does.
2. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
- **Databricks:** `terraform destroy` removed everything from Days 11–12.
- **Azure:** nothing was created.
- Cost: **$0**, and your two credit screenshots show it.

## What I learned
*(Write this yourself: 3–5 sentences. Compare clicking a job together on Day 6 with writing it today.)*

## Check your understanding
**The Data Factory copy for SA1 fails, and the other four work. What happens to the build, and why is that the right behaviour?**

The build never starts. The `DatabricksJob` activity depends on the `ForEach` with the condition `Succeeded`, and one failed copy makes the whole loop fail. That's right, because a Gold table built from four regions would look complete but be wrong: the NEM totals would be short, and nobody would notice until a report was off. A failed run with a clear error is better than a quiet, wrong table. Fix the copy, and rerun the pipeline.
