# Day 11 · Terraform builds the platform, without spending

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours.

**Where this fits in the case.** So far you clicked things into existence: a workspace, a volume, an Azure OpenAI resource. A company can't run like that. Nobody can review a click, repeat it in a second region, or undo it cleanly. Terraform writes the platform down as code. You review a **plan** of what will change, then **apply** it, and **destroy** it when you're done.

**About money: read this first.** The full Azure platform in this lesson costs real money while it runs:
- **On a free Azure account,** the charges come out of your US$200 sign-up credit, which is about A$300.
- **At work,** your company pays for every hour.

We estimate a live run of Days 11–12 at **US$2–10**, mostly Azure Databricks compute while the job runs. Today you **prove the Azure code without paying**. `terraform plan` shows exactly what would be created, and creates nothing. Then you run a real `apply` and `destroy` against your **free** Databricks workspace. To show nothing was spent, you take a screenshot of your Azure credit **before** today and **after** Day 12.

All steps were checked on 24 December 2026, with Terraform 1.17, Azure CLI 2.94 and Databricks Free Edition. The Azure steps stop at `plan`.

## Goal
Write Terraform for an Azure data platform: resource group, Data Lake storage (ADLS Gen2), Key Vault, Data Factory and an Azure Databricks workspace. Check it with `plan`, without applying it. Then use Terraform for real on Databricks Free Edition to create a schema, a volume and a secret scope. By the end of the day you have **a clean Azure `terraform plan`** and **a real `terraform apply` output**.

## Skills this proves
- **Terraform**: providers, resources, variables, outputs, state, and the plan → apply → destroy cycle.
- **Azure Data Lake (ADLS Gen2)**: a storage account with a hierarchical namespace, the kind Spark and Data Factory use.
- **Key Vault and security**: no keys in code, sign-in through managed identities and roles, encrypted connections only (TLS 1.2), no public files.
- **Cost control**: reading a plan *before* spending, and knowing what each resource charges for.

## Builds on what you know
If you've written CloudFormation, Pulumi or Ansible, Terraform works the same way: you describe the end state, and the tool works out the steps. If you haven't, think of a shopping list (the `.tf` files) and a receipt of what you already have (the **state file**). `plan` compares the two and lists what would change.

## Before you start
- Day 10 done.
- Cost today: **$0**. `plan` only reads, and Databricks Free Edition is free.
- Install Terraform and the Azure CLI:

```bash
# Install Terraform (from HashiCorp) and the Azure CLI (from Microsoft)
brew tap hashicorp/tap
brew install hashicorp/tap/terraform azure-cli
```

On an Apple-chip Mac, if Homebrew says *Cannot install under Rosetta 2*, put `arch -arm64` in front: `arch -arm64 brew install hashicorp/tap/terraform azure-cli`.

**Check it worked:** `terraform version` prints `Terraform v1.17` or newer, and `az version` prints `"azure-cli": "2.94…"` or newer.

## Steps

### 1. Record your Azure credit before you start (10 min)

**Why.** You'll show at the end of Day 12 that today cost nothing. You need the starting number for that.

1. In the Azure portal, search for **Cost Management + Billing** and open your billing account.
2. Click **Billing** → **Billing profiles**, then click your profile.
3. Click **Payment methods**, then the **Azure credits** tab.

**Check it worked:** you see your **Available balance** and **% of your total available credit used**. Write both down. Take this screenshot from the **Azure credits** tab, not **Payment methods**: that tab shows part of your card number.

![Azure credits before Day 11: A$301.36 available, equal to US$200, 0.00% used, expiring 22 January 2027](img/day-11/11-01-credit-before.jpg)

Our balance was still the full US$200 after Days 8–10. Those days used a few cents of Azure OpenAI, and Azure takes a day or two to show small charges.

### 2. Sign in to Azure and check your quota (15 min)

```bash
# Opens your browser: pick the account you used on Day 8
az login
```

```bash
# Save your subscription ID in this terminal only: it never goes in a file
export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
```

```bash
# How many vCPUs (virtual processors) you may run in Australia East
az vm list-usage --location australiaeast -o table | grep -i "Total Regional vCPUs"
```

**Check it worked:** a line like `Total Regional vCPUs  0  4` (in use, then limit). A free account allows only a few vCPUs per region. An Azure Databricks cluster on classic compute needs at least 4, which is one reason this lesson stays at `plan`. Serverless jobs, which the Day 12 job uses, don't count against this quota.

**If it prints nothing,** your subscription hasn't switched on the compute service yet. This is normal for a new account. Check with:

```bash
# Prints NotRegistered on a new subscription
az provider show -n Microsoft.Compute --query registrationState -o tsv
```

Azure registers the service the first time you create a virtual machine. You don't need it today, so leave it as it is.

### 3. Get the Terraform code (15 min)

From the course repository, copy:
- `docs/labs/solutions/day-11/azure/` into `infra/azure/` in your repository;
- `docs/labs/solutions/day-11/databricks/` into `infra/databricks/`.

Add these lines to your `.gitignore`. Terraform state and variable files can hold secrets and IDs, so they never go in Git:

```
# Terraform: state and plans can hold secrets; keep .terraform.lock.hcl in Git
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
*.tfvars
!*.tfvars.example
crash.log
```

### 4. Read the Azure code before you run it (30 min)

Open `infra/azure/main.tf`. Each resource has a comment saying what it's for and what it charges for:

| Resource | What it is | What you pay for |
|---|---|---|
| `azurerm_resource_group` | A folder for everything below, deleted in one step | nothing |
| `azurerm_storage_account` (`is_hns_enabled = true`) | ADLS Gen2: the data lake for raw files | data stored per GB-month, and operations |
| `azurerm_key_vault` | Keeps secrets out of code | each secret operation |
| `azurerm_data_factory` | Copies files and starts jobs (Day 12) | each activity run, and data movement hours |
| `azurerm_role_assignment` | Lets Data Factory write to the lake **without a key** | nothing |
| `azurerm_databricks_workspace` (`premium`) | Azure Databricks | the workspace is free; compute is charged while it runs |

The security choices are in the code, so a reviewer can check them:
- `shared_access_key_enabled = false`: the storage account accepts no account keys, only Microsoft Entra sign-in. Data Factory uses its **managed identity** (an identity Azure gives the service), with a role on the storage account.
- `allow_nested_items_to_be_public = false` and `min_tls_version = "TLS1_2"`: no public files, and only modern encrypted connections.
- `rbac_authorization_enabled = true` on Key Vault: access is controlled by Azure roles, which show up in reviews.
- `resource_provider_registrations = "none"` in `versions.tf`: Terraform makes no changes to your subscription during `plan`.
- No subscription ID, tenant, key or password appears in any `.tf` file. The subscription comes from `ARM_SUBSCRIPTION_ID` in your terminal.

### 5. Plan the Azure platform, and stop there (20 min)

```bash
# Download the Azure provider (about 1 minute the first time)
cd infra/azure
terraform init
```

```bash
# Check formatting and spelling of the code
terraform fmt -check
terraform validate
```

```bash
# Show what WOULD be created. This reads your subscription and changes nothing
terraform plan
```

**Check it worked:** `validate` prints `Success! The configuration is valid.` The plan lists 8 resources, each with a `+`: the random name suffix, the resource group, storage account, `landing` filesystem, Key Vault, Data Factory, role assignment and Databricks workspace. It ends with `Plan: 8 to add, 0 to change, 0 to destroy.` Read the plan from top to bottom: every name, region and setting you see is what Azure would build.

**Do not run `terraform apply` here.** That is the step that creates the resources and starts charging. This course never applies the Azure code: the plan is the proof.

```bash
cd ../..
```

### 6. Apply for real, on Databricks Free Edition (20 min)

The same plan → apply cycle, against your free workspace. `infra/databricks/main.tf` creates:
- a schema `workspace.tf_lab`;
- a volume `landing` in it;
- a secret scope `tf-lab`.

```bash
# Pick the Databricks CLI profile you signed in with on Day 1 (list them with: databricks auth profiles)
export DATABRICKS_CONFIG_PROFILE=<your-profile-name>
cd infra/databricks
terraform init
```

```bash
# Save the plan to a file, so apply does exactly what you reviewed
terraform plan -out=day11.tfplan
```

**Check it worked:** `Plan: 3 to add, 0 to change, 0 to destroy.`

```bash
# Create the three resources
terraform apply day11.tfplan
```

**Check it worked:**

```
databricks_secret_scope.tf_lab: Creation complete after 4s [id=tf-lab]
databricks_schema.tf_lab: Creation complete after 5s [id=workspace.tf_lab]
databricks_volume.landing: Creation complete after 1s [id=workspace.tf_lab.landing]

Apply complete! Resources: 3 added, 0 changed, 0 destroyed.

Outputs:

schema_full_name = "workspace.tf_lab"
volume_path = "/Volumes/workspace/tf_lab/landing"
```

In Databricks, open **Catalog** → `workspace` → `tf_lab`. The `landing` volume is there, created by code.

![Catalog Explorer: the schema tf_lab with its volume landing, both created by Terraform](img/day-11/11-02-tf-lab-schema.jpg)

```bash
# Run plan again: it should find nothing to do
terraform plan
```

**Check it worked:** `No changes. Your infrastructure matches the configuration.` This is the point of Terraform: the code and the real thing agree, and drift shows up in the next plan.

```bash
cd ../..
```

Leave these three resources in place: Day 12 adds a job to them, then destroys everything.

### 7. Keep secrets out of code (15 min)

Both platforms have a safe for secrets: **Key Vault** on Azure, and the **secret scope** on Databricks. Terraform creates the empty safe. The secret goes in by hand, the same way as Days 8–9:

```bash
# Example only: copy a value, then put it in the tf-lab scope from the clipboard
pbpaste | databricks secrets put-secret tf-lab example
```

You don't need a secret today, so you can skip this command.

**Why not create the secret in Terraform?** Terraform writes every value it manages into its **state file** in plain text. A secret created by Terraform sits in `terraform.tfstate` on your laptop, or in a shared state store at work. That's why `*.tfstate` is in `.gitignore`. It's also why we create the safe with Terraform, but put the secret in by hand.

### 8. Save to GitHub (15 min)

```bash
# Stage the Terraform code, the lock files and .gitignore
git add .gitignore infra/azure/*.tf infra/azure/terraform.tfvars.example infra/azure/.terraform.lock.hcl infra/databricks/*.tf infra/databricks/.terraform.lock.hcl
```

```bash
# Check the list: no .tfstate, .tfplan or .terraform/ folder
git status --short
```

```bash
# Should print nothing: no subscription or tenant ID (a GUID) in the code
git grep -nE "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}" -- infra
```

```bash
git commit -m "Day 11: Terraform for the Azure platform (plan) and Databricks (applied)"
git push
```

### 9. Finish the day (10 min)
1. Check each screenshot shows **no** email, subscription ID, card number or workspace address. Black it out if it does.
2. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
- **Azure:** nothing to clean up. Nothing was created, so there is no `terraform.tfstate` in `infra/azure/` and nothing to destroy. `az group list -o table` shows no `rg-lakehouse-tf` group.
- **Databricks:** keep `tf_lab` for Day 12, which destroys it with Terraform.
- Cost today: **$0**. You'll confirm it with the "after" credit screenshot on Day 12.

## What I learned
*(Write this yourself: 3–5 sentences. One thing the plan told you that you'd have missed by clicking, and one security choice you'd defend in a code review.)*

## Check your understanding
**Your teammate wants to put the storage account key into `main.tf`, so Data Factory can write to the lake. What do you tell them?**

Two things. First, anything in a `.tf` file ends up in Git, and anything Terraform manages ends up in the state file in plain text, so a key there leaks twice. Second, a key isn't needed at all. Data Factory has a managed identity, and the role assignment `Storage Blob Data Contributor` lets that identity write to the lake. With `shared_access_key_enabled = false`, the storage account doesn't even accept keys. Access is then controlled by roles you can see and review, and there's nothing to rotate or leak.
