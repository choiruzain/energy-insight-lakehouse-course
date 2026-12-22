# Day 11 · Terraform builds the Azure platform

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-26. **Draft outline:** the full step-by-step instructions and screenshots are added on the day.

## Goal
Terraform builds the Azure platform. By the end of the day you have: **`terraform apply` output**.

## Skills this proves
- **Terraform**
- **Azure Data Lake**
- **Key Vault**
- **Security**

## Builds on what you know
If you've written infrastructure as code (Terraform, Pulumi, CloudFormation) or set up a private network: the same ideas, on Azure.

## Before you start
- Day 10 finished, and your repository cloned (Day 1, step 0).
- Cost today: see **Clean up and cost**: Azure is not free.

## Steps

### 1. Check the vCPU quota for Azure Databricks

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-11/01-check-the-vcpu-quota.png`

### 2. Write Terraform for resource group, ADLS Gen2, Key Vault, Data Factory and Azure Databricks

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-11/02-write-terraform-for-resource.png`

### 3. Run `terraform plan` and `terraform apply`

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-11/03-run-terraform-plan-and.png`

### 4. Store secrets in Key Vault, not in code

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-11/04-store-secrets-in-key.png`

### 5. Fill proof link, built and learned

*Steps to be written as you work through it: each command in its own block with a `#` line above it, then **Check it worked**: the check command in its own block, then what you should see.*

> Screenshot: `img/day-11/05-fill-proof-link-built.png`

### 6. Close the day
1. Put your screenshots in `notes/day-11/`. Check that each shows **no** email, account ID, key or address. Crop or blur if it does.
2. Write `notes/day-11/notes.md`: what surprised you, what went wrong and how you fixed it.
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
