# Day 1 · Databricks workspace and Unity Catalog basics

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. You start from nothing: no software to install, no data on your computer.

## Goal
Build your first lakehouse in Databricks. By the end of the day you have three months of real Australian electricity market data in Unity Catalog as **Bronze**, **Silver** and **Gold** tables, and your numbers agree with the energy regulator's: **15** half-hours above $5,000/MWh in Victoria from April to June 2025.

## Skills this proves
- **Databricks:** workspace, serverless notebooks, SQL Editor.
- **Unity Catalog:** the three-level name `catalog.schema.table`, schemas, volumes.
- **PySpark and Delta Lake:** reading raw files, typing and checking rows, saving tables.
- **Data quality:** every raw row ends up either clean or rejected with a reason. None disappear.

## Builds on what you know
| If you've used a cloud platform | Today |
|---|---|
| A cloud **project or account** (AWS, Azure, Google Cloud, OpenStack) holds your servers and storage | A Databricks **workspace** holds your notebooks, data and compute |
| A storage **volume** you attach to a virtual machine | A Unity Catalog **volume** stores files Spark can read |
| You start a virtual machine, then run code on it | **Serverless** compute: Databricks starts it when you run a cell |
| Tables in a managed database (e.g. Amazon RDS) | **Delta tables** in a catalog, queried with SQL |

New to cloud? That's fine: each step says exactly what to click.

New today: tables are registered in a **catalog**, so anyone with access finds them by name, without knowing which files hold them.

## Before you start
- A web browser, an email address, and a computer with a terminal: **Terminal** on Mac, **PowerShell** on Windows.
- About 40 extra minutes the first time, for step 0.
- Cost today: **$0**. Databricks Free Edition never asks for a card.

## Steps

### 0. Set up GitHub and Git (first time only, 40 min)
Every day ends by saving your work to **GitHub**, so each day has a link that shows what you built. Set this up once, now.

**0a. Make a GitHub account and a repository (10 min, in the browser)**
1. Sign up at `https://github.com` (free). Your user name appears in every link to your work.
2. Your picture (top right) → **Settings** → **Emails** → tick **Keep my email addresses private**. Note the **noreply** address shown there: you use it in 0c.
3. Make your own copy of the course: open `https://github.com/choiruzain/energy-insight-lakehouse-course` → green **Use this template** → **Create a new repository**. Name: `energy-insight-lakehouse-work`. Choose **Public**, so your links open for anyone. **Create repository**. You now have the lab sheets and a `notebooks/` folder, with a starter copy of the Day 1 notebook, in a repository that is yours.
4. Never put passwords, keys, tokens or account IDs in this repository: everything in a public repository can be read by anyone, forever.

**0b. Install Git (10 min)**

**Mac, first:** the commands in these sheets have a `#` line above them that explains what they do. Mac's Terminal treats a pasted `#` line as a command and answers `command not found`. Run this once so it skips them:

```bash
echo 'setopt interactive_comments' >> ~/.zshrc && source ~/.zshrc
```

```bash
# Check whether Git is installed: a version number means yes, skip to 0c
git --version
```

**Mac:** run this, then click **Install** in the window that opens (5–15 min).

```bash
# Install Apple's command line tools, which include Git
xcode-select --install
```

**Windows:** download Git from `https://git-scm.com/downloads`, run the installer and keep every suggested setting. Then close and reopen PowerShell.

**Linux (Ubuntu):**

```bash
# Refresh the list of available software
sudo apt update

# Install Git
sudo apt install -y git
```

**Check it worked:** run

```bash
git --version
```

You should see a version number, such as `git version 2.50.1`.

**0c. Tell Git who you are (5 min)**

```bash
# The name shown on your commits
git config --global user.name "Your Name"

# Your GitHub noreply address from 0a, so your real email stays private
git config --global user.email "YOUR_NOREPLY_EMAIL"

# Call the first branch "main", as GitHub does
git config --global init.defaultBranch main

# Show the settings to check them
git config --global --list
```

**0d. Sign in to GitHub from your computer (5 min)**
Install GitHub's command line tool, `gh`, and sign in through the browser. Later days use it to open pull requests and close Issues.

**Windows** (PowerShell), then close and reopen PowerShell:

```powershell
# Install GitHub CLI
winget install --id GitHub.cli -e
```

Then run `gh auth login` as in the Mac block below.

**Mac:**

```bash
# Install GitHub CLI (with Homebrew; without Homebrew, download it from https://cli.github.com)
brew install gh

# Sign in: choose GitHub.com, HTTPS, "Login with a web browser", and type the code it shows into the browser
gh auth login
```

**Check it worked:** run

```bash
gh auth status
```

You should see **Logged in to github.com**.

**0e. Copy your repository to your computer (5 min)**

```bash
# Go to the folder where you keep projects (here: Documents)
cd ~/Documents

# Download your repository (put your own user name in the address)
git clone https://github.com/YOUR-USERNAME/energy-insight-lakehouse-work.git

# Go into it
cd energy-insight-lakehouse-work

# Make sure the notebooks folder is there (no error if it already is)
mkdir -p notebooks
```

Windows (PowerShell): use `New-Item -ItemType Directory -Force notebooks` in place of the last line.

**0f. Create today's Issue (2 min).** Each day has one GitHub Issue: a to-do card you close at the end with your proof link. Inside your repository folder:

```bash
# Create the Day 1 Issue
gh issue create --title "Day 1: Databricks workspace and Unity Catalog basics" --body "Bronze, Silver and Gold tables, and the AER match (15)."
```

**Check it worked:** it prints a link ending in `/issues/` and a number. Note the number: you close this Issue in step 10. Every later day starts the same way, with that day's title.

**Check it worked:** run

```bash
git status
```

You should see **On branch main** and **nothing to commit**. Write down where this folder is: every day's work goes here.

The full routine for saving each day's work (status, commit, push, pull request) is in the **Git guide**, *Save your work to GitHub, step by step*.

### 1. Sign up for Databricks Free Edition (20 min)
1. Open `https://www.databricks.com/learn/free-edition` and choose **Sign up**.
2. Use a personal email or Google account rather than a university or work one, so the workspace stays yours.
3. Wait for the workspace to open. The left bar shows **Workspace**, **Catalog**, **Jobs & Pipelines** and **SQL Editor**.

![The Databricks Free Edition home page: Welcome to Databricks, with a day streak and Learn the basics courses](img/day-01/01-home.png)

The home page opens on **Welcome to Databricks**, with learning shortcuts (day streak, courses). The left bar with **Workspace**, **Catalog**, **Jobs & Pipelines** and **SQL Editor** is on the left of the same page; if it's hidden, click the **☰** menu at the top left. When you take screenshots, leave out the browser's address bar: it shows your workspace's own address.

**Check it worked:** the left bar shows **Catalog**.

### 2. Create the schema and the volume (20 min)
Free Edition gives you one catalog called `workspace`. Inside it you add a **schema** (a folder of tables) and a **volume** (a folder of files).

**Two things are called "workspace".** The left-bar item **Workspace** holds your notebooks and files, not data. The **catalog** `workspace` holds data: find it under left bar → **Catalog** → **My organization** → `workspace`. A new catalog has two schemas, `default` and `information_schema`.

![Catalog Explorer: left bar Catalog, the catalog workspace open with its schemas default and information_schema, the system catalog below, and the Create schema button marked](img/day-01/02a-catalog-workspace.png)

Below `workspace` you also see the catalog **`system`**: Databricks' own records (usage, billing, audit). You only read it; don't create anything there.

```
workspace          catalog (top level)
 └─ grid           schema: a folder for tables
     └─ raw        volume: a folder for files
```

You can make the schema and volume with SQL (below) or with buttons. **With buttons:** click **Create schema**, and fill in the window:

| Field | Enter |
|---|---|
| Schema name | `grid` |
| Storage location | leave both boxes empty: Databricks uses its default storage (the "metastore root location") |
| Access requests | nothing to do: it only says who is asked when someone wants access |
| Comment | `Australian electricity market data (AEMO)` |

![The Create a new schema window filled in: Schema name grid, storage location empty, Access requests email blacked out, Comment 'Australian electricity market data (AEMO)', and the Create button marked](img/day-01/02b-create-schema.png)

An **external location** is your own cloud storage (an Azure or AWS storage account) linked to Databricks; not needed until week 2. Click **Create**. The new schema appears in the tree, between `default` and `information_schema` (they're in alphabetical order):

![The Catalog tree: workspace now holds default, grid (marked) and information_schema](img/day-01/02c-schema-grid.png)

Then click `grid` in the tree, and **Create** (top right) → **Volume**:

![The Create menu open, with Volume at the top](img/day-01/02d-create-volume-menu.png)

In the window, **Volume name** `raw`, **Volume type** **Managed volume**, and check that catalog and schema say `workspace` and `grid` → **Create**. *Managed* means Unity Catalog decides where the files are stored and looks after them; an *external* volume points at your own cloud storage (week 2).

![Create a new volume: name raw, Managed volume selected, catalog workspace and schema grid](img/day-01/02e-create-volume.png)

1. Left bar → **SQL Editor**. Paste and run:

```sql
CREATE SCHEMA IF NOT EXISTS workspace.grid
  COMMENT 'Australian electricity market data (AEMO)';
CREATE VOLUME IF NOT EXISTS workspace.grid.raw
  COMMENT 'Raw AEMO CSV files, exactly as downloaded';
```

2. Left bar → **Catalog** → `workspace` → `grid`. You see the volume `raw`.

![The volume raw open in Catalog Explorer: workspace → grid → Volumes (1), path /Volumes/workspace/grid/raw, no files yet](img/day-01/02-catalog.png)

The volume's **path** is `/Volumes/workspace/grid/raw`: `/Volumes/<catalog>/<schema>/<volume>/`. Spark code finds files in a volume by this path. It's empty for now; the AEMO files go in at step 4.

**Check it worked:** in a new `%sql` cell, run

```sql
SHOW VOLUMES IN workspace.grid;
```

You should see one row, `raw`.

### 3. Test what your workspace can reach (20 min)
Free Edition limits which websites your code can reach. This test decides how data gets in, today and for the rest of the course.

1. Left bar → **Workspace** (the first item). You land in your **Home** folder (Workspace › Users › your email): only you see it. Top right → **Create** → **Notebook**.

   ![The Workspace page: Workspace marked in the left bar, Home folder open, and the Create menu with Notebook marked; email blacked out](img/day-01/03a-create-notebook.png)

   The notebook opens as "Untitled Notebook" with today's date: click the name (top left) and rename it `day01_lakehouse`. At the top right, compute should say **Serverless**; if it says **Connect**, click it and choose **Serverless**.
2. First cell (run with Shift+Enter). **Copy code from the web page's Copy button, not from the PDF:** a long line that wraps in the PDF can pick up a space or line break when copied, and a space inside an address gives a 404.

```python
# requests is Python's tool for fetching web pages
import requests

# AEMO's address (with www.), split in two so no line is long
base = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"
aemo = base + "PRICE_AND_DEMAND_202506_VIC1.csv"

# The two sites to test: AEMO's data files, and Azure (needed in week 2)
targets = {
    "AEMO price files": aemo,
    "Azure management": "https://management.azure.com",
}

# Try each site for up to 15 seconds and print whether it answered
for name, url in targets.items():
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        print(f"{name:20} reached, HTTP {r.status_code}")
    except Exception as e:
        print(f"{name:20} BLOCKED: {type(e).__name__}")
```

Any HTTP code means **reached**. 400, 401 or 403 is normal for Azure without a key. **BLOCKED** means the workspace cannot get there.

For AEMO, check the number too: **200** means the file came back. **404** means the site answered but the file isn't at that address: AEMO moved its files to `www.aemo.com.au` (the address without `www.` now only redirects). If you still get 404 with `www.`, use route B.

![The day01_lakehouse notebook on Serverless: the test cell's output reads "AEMO price files reached, HTTP 200" and "Azure management reached, HTTP 400"](img/day-01/03-connectivity.png)

Here AEMO answered **200**: route A. (This first run used the address without `www.`; Databricks followed AEMO's redirect, so it worked too. The `www.` address skips the redirect.) Azure's **400** means reached, with no key yet: fine.

**Check it worked:** one line per site. Write the result down: it decides your route below, and goes in today's notes in the tick form.

| AEMO result | Your data route |
|---|---|
| reached | **Route A:** the notebook downloads the files itself (step 4A) |
| blocked | **Route B:** download in your browser, upload to the volume (step 4B) |

If Azure is blocked, nothing changes until Day 10, which has a plan for it.

### 4A. Route A: the notebook downloads the data (15 min)
New cell:

```python
# requests fetches web pages
import requests

# Where the files go (the volume from step 2) and where they come from
VOLUME = "/Volumes/workspace/grid/raw"
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# One file per month: April, May and June 2025, Victoria (VIC1)
for month in ["202504", "202505", "202506"]:
    name = f"PRICE_AND_DEMAND_{month}_VIC1.csv"

    # Download the file (wait up to 60 seconds)
    data = requests.get(BASE + name, timeout=60,
                        headers={"User-Agent": "Mozilla/5.0"}).content

    # Stop if AEMO sent something other than the expected CSV (an error page, say)
    assert data.startswith(b"REGION,SETTLEMENTDATE"), f"{name}: not the expected CSV"

    # Save it in the volume, exactly as downloaded
    with open(f"{VOLUME}/{name}", "wb") as f:
        f.write(data)
    print(name, len(data) // 1024, "KB")
```

![The download cell and its output: PRICE_AND_DEMAND_202504_VIC1.csv 388 KB, 202505 400 KB, 202506 390 KB. A grey Docstring box shows the help for startswith](img/day-01/04a-download.png)

The grey **Docstring** box appears when your mouse rests on a word in the code: Databricks shows that function's built-in help. Move the mouse away and it goes.

**Check it worked:** three lines, one per month, each about 390 KB. In **Catalog** → `workspace` → `grid` → **Volumes** → `raw`, the three CSV files are listed (click **Refresh** if not).

![The volume raw at /Volumes/workspace/grid/raw listing PRICE_AND_DEMAND_202504, 202505 and 202506_VIC1.csv, 388.50, 400.67 and 390.80 KB](img/day-01/04-volume-files.png)

A volume behaves like a folder, so ordinary Python `open()` can write to it.

### 4B. Route B: download in the browser, then upload (20 min)
**Skip this if 4A worked.** Route B is for a workspace that cannot reach AEMO (step 3 said BLOCKED): your own computer fetches the files, and you carry them into the volume by hand. You get the same three files either way.

1. Open each of these three links in your browser. Each one saves a CSV file into your **Downloads** folder:
   - `https://www.aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_202504_VIC1.csv`
   - `https://www.aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_202505_VIC1.csv`
   - `https://www.aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_202506_VIC1.csv`
2. In Databricks: **Catalog** → `workspace` → `grid` → **Volumes** → `raw` → **Upload to this volume**. Drag the three files in from Downloads and click **Upload**. If it says **Conflicts detected**, the files are already there (you did 4A): click **Cancel**.

**Check it worked (both routes):** in a new cell of the `day01_lakehouse` notebook, run

```python
# List the files in the volume
display(dbutils.fs.ls("/Volumes/workspace/grid/raw/"))
```

You should see three files of about 400 KB each.

![Notebook cell running display(dbutils.fs.ls("/Volumes/workspace/grid/raw/")) and returning three rows: PRICE_AND_DEMAND_202504_VIC1.csv (397820 bytes), 202505 (410287 bytes) and 202506 (400176 bytes)](img/day-01/04b-volume-ls.png)

**What's in a file:** one row per 5 minutes. `TOTALDEMAND` is demand in megawatts. `RRP` is the price in dollars per megawatt-hour. Look at the first rows:

```python
display(spark.read.csv("/Volumes/workspace/grid/raw/", header=True).limit(5))
```

![Notebook cell running display(spark.read.csv("/Volumes/workspace/grid/raw/", header=True).limit(5)) and showing 5 rows with columns REGION, SETTLEMENTDATE, TOTALDEMAND, RRP and PERIODTYPE](img/day-01/04c-raw-preview.png)

### 5. Bronze: keep the rows exactly as published (40 min)
Bronze is your safety copy: everything as AEMO published it, plus which file each row came from. Every column is read as text, so nothing can fail to load.

```python
# Spark's column functions (F) and windows, used in this and later steps
from pyspark.sql import functions as F, Window

# All three monthly files in the volume: * matches 202504, 202505 and 202506
RAW = "/Volumes/workspace/grid/raw/PRICE_AND_DEMAND_*_VIC1.csv"

# The five columns in AEMO's files, in order
COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]

# Read every column as text (STRING), so no row can fail to load,
# and add the name of the file each row came from
bronze = (spark.read.csv(RAW, header=True,
                         schema=", ".join(f"{c} STRING" for c in COLUMNS))
          .select(*COLUMNS, F.col("_metadata.file_name").alias("source_file")))

# Save it as a Delta table registered in Unity Catalog, replacing any earlier copy
bronze.write.mode("overwrite").saveAsTable("workspace.grid.bronze_price_demand")

# Count the rows in the saved table
print(spark.table("workspace.grid.bronze_price_demand").count())
```

`saveAsTable` registers the table **by name** in Unity Catalog. Nobody needs to know where its files live.

**Check it worked:** the count is **26,208**: 91 days × 288 five-minute intervals a day.

![Output of the Bronze cell showing the bronze DataFrame with all six columns typed as string and the row count 26208](img/day-01/05-bronze-count.png)

### 6. Silver: type every value and label bad rows (1.5 hours)
Silver holds rows you can trust. Each row is checked, and a bad row gets a **reason** instead of disappearing.

```python
b = spark.table("workspace.grid.bronze_price_demand")
typed = b.select(
    F.col("REGION").alias("region"),
    # AEMO writes 2025/06/12 18:05:00. Market time has no time zone, so TIMESTAMP_NTZ keeps it as written.
    F.expr(r"""CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$'
               THEN try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ) END""").alias("interval_end"),
    F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
    F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
    "source_file",
)
reason = (F.when(F.col("region").isNull(), "missing region")
           .when(F.col("interval_end").isNull(), "bad date")
           .when(F.col("demand_mw").isNull(), "missing demand")
           .when(F.col("price").isNull(), "missing price"))
labelled = typed.withColumn("reject_reason", reason)

# The second copy of the same region and interval is a duplicate. Only good rows compete.
copy = F.row_number().over(Window.partitionBy("region", "interval_end", F.col("reject_reason").isNull())
                                 .orderBy("source_file", "demand_mw", "price"))
checked = (labelled.withColumn("n", copy)
           .withColumn("reject_reason", F.when(F.col("reject_reason").isNull() & (F.col("n") > 1), "duplicate")
                                         .otherwise(F.col("reject_reason")))
           .drop("n"))

# AEMO labels each interval by its END: the interval ending 00:00 belongs to the day before.
start = F.expr("interval_end - INTERVAL 5 MINUTES")
silver = (checked.where("reject_reason IS NULL").drop("reject_reason")
          .withColumn("market_day", F.to_date(start))
          .withColumn("half_hour", F.hour(start) * 2 + F.floor(F.minute(start) / 30)))

silver.write.mode("overwrite").saveAsTable("workspace.grid.silver_price_demand")
checked.where("reject_reason IS NOT NULL").write.mode("overwrite").saveAsTable("workspace.grid.rejected_price_demand")
```

![Output of the Silver write cell showing Hide performance (2) with two completed writes reading 26,208 rows each, and five DataFrames: b, checked, labelled, silver, typed](img/day-01/05a-silver-write.png)

Under **See performance (2)**, Databricks lists two jobs: one writes `silver_price_demand` and the other writes `rejected_price_demand`. Each reads all 26,208 Bronze rows because Spark runs the pipeline once per write. Below that, the five DataFrames (`b`, `typed`, `labelled`, `checked`, `silver`) show each stage your rows passed through before saving.

**Check it worked:** no row was lost.

```python
counts = {t: spark.table(f"workspace.grid.{t}").count()
          for t in ["bronze_price_demand", "silver_price_demand", "rejected_price_demand"]}
print(counts)
assert counts["bronze_price_demand"] == counts["silver_price_demand"] + counts["rejected_price_demand"]
```

![The Silver check cell showing {'bronze_price_demand': 26208, 'silver_price_demand': 26208, 'rejected_price_demand': 0} with no assertion error](img/day-01/05-counts.png)

All 26,208 rows passed the checks, so `silver_price_demand` holds 26,208 rows and `rejected_price_demand` holds 0. If a later file has a bad date or missing price, it lands in `rejected_price_demand` with its reason instead of failing the load.

**Special case (optional): see the rejection rules catch bad rows**
Because AEMO's April–June 2025 files are clean, `rejected_price_demand` is empty today. To see the rules work without changing your saved tables, run this in a new cell. Here `sample` stands in as a tiny five-row **Bronze** input in memory, so you can check the **Silver** (kept) and **Rejected** outputs:

```python
# Build five test rows in memory only (nothing is saved to Unity Catalog)
cols = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "source_file"]
sample = spark.createDataFrame([
    ("VIC1", "not a date", "5000", "100", "bad.csv"),
    ("VIC1", "2025/06/12 18:05:00", "5000", "abc", "bad.csv"),
    ("VIC1", "2025/06/12 18:05:00", None, "100", "bad.csv"),
    ("VIC1", "2025/06/12 18:05:00", "5000", "100", "a.csv"),
    ("VIC1", "2025/06/12 18:05:00", "5000", "100", "b.csv"),
], cols)

# Apply the same typing, rejection and duplicate rules as Step 6
date_sql = (
    r"CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} "
    r"[0-9]{2}:[0-9]{2}:[0-9]{2}$' THEN "
    r"try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ) END"
)
s_typed = sample.select(
    F.col("REGION").alias("region"),
    F.expr(date_sql).alias("interval_end"),
    F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
    F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
    "source_file",
)
s_reason = (
    F.when(F.col("region").isNull(), "missing region")
     .when(F.col("interval_end").isNull(), "bad date")
     .when(F.col("demand_mw").isNull(), "missing demand")
     .when(F.col("price").isNull(), "missing price")
)
s_lab = s_typed.withColumn("reject_reason", s_reason)
s_win = Window.partitionBy(
    "region", "interval_end", F.col("reject_reason").isNull()
).orderBy("source_file", "demand_mw", "price")
s_checked = (
    s_lab.withColumn("n", F.row_number().over(s_win))
         .withColumn(
             "reject_reason",
             F.when(
                 F.col("reject_reason").isNull() & (F.col("n") > 1),
                 "duplicate",
             ).otherwise(F.col("reject_reason")),
         )
         .drop("n")
)

# Show the four rejected rows and the reason each was caught
display(s_checked.where("reject_reason IS NOT NULL"))
```

**Check it worked:** four rows appear with `reject_reason` set to `bad date`, `missing price`, `missing demand` and `duplicate` (from `b.csv`; the first copy in `a.csv` is kept). Your saved `workspace.grid` tables stay unchanged.

![Table output showing four rejected rows from the sample: bad date, missing demand, missing price and duplicate](img/day-01/05b-sample-rejected.png)

Check the sample counts in the same way (`bronze = silver + rejected`), to confirm no row was lost:

```python
# Check the sample counts: 5 bronze = 1 silver + 4 rejected
s_counts = {
    "bronze": sample.count(),
    "silver": s_checked.where("reject_reason IS NULL").count(),
    "rejected": s_checked.where("reject_reason IS NOT NULL").count(),
}
print(s_counts)
assert s_counts["bronze"] == s_counts["silver"] + s_counts["rejected"]
```

**Check it worked:** `{'bronze': 5, 'silver': 1, 'rejected': 4}` with no error.

### 7. Gold: one row per day (40 min)
Gold answers business questions directly. Here: what happened each day?

Open a new cell and switch it to SQL — either click **Python** at the top right of the cell and choose **SQL**, or type `%sql` on the first line:

```sql
%sql
CREATE OR REPLACE TABLE workspace.grid.gold_daily AS
SELECT region, market_day,
       count(*)                          AS intervals,
       round(avg(price), 2)              AS avg_price,
       max(price)                        AS max_price,
       max(demand_mw)                    AS peak_demand_mw,
       count_if(price > 5000)            AS intervals_over_5000
FROM workspace.grid.silver_price_demand
GROUP BY region, market_day;

SELECT * FROM workspace.grid.gold_daily ORDER BY max_price DESC LIMIT 5;
```

**Check it worked:** 5 rows, with **2025-06-12** first (`max_price` **17500** and `intervals` **288**).

![Output of the Gold SQL cell showing the top 5 most expensive days in VIC1, with 2025-06-12 first at max_price 17500](img/day-01/06-gold-top5.png)

**Why `%sql` works here (PaaS vs IaaS):** Databricks is a managed platform (**PaaS** — Platform as a Service): Spark, Delta Lake, Unity Catalog and the SQL engine are already installed and wired together for you. Put `%sql` at the top of a cell and it runs straight against the table Python just saved. On a bare cloud virtual machine like the Day 0 Oracle VM (**IaaS** — Infrastructure as a Service), you start from scratch and install Java, Python, Spark and Delta Lake yourself; there is no `%sql` notebook magic, so in a Python script you run SQL with `spark.sql("SELECT ...")` instead.

**What is a lakehouse?** A **data lake** holds raw files (like our CSVs and Parquet files) and works well with Python and Spark. A **data warehouse** holds structured tables with schemas, transactions and fast **SQL**. A **lakehouse** brings both together on **one copy of the data** (Delta Lake files registered in Unity Catalog): Python builds Bronze and Silver, and SQL builds Gold and runs reports on the exact same tables without copying data into a separate database. Inside the Databricks workspace, one notebook also brings **Python**, **`%sql`** and **Markdown** notes together in a single place.

### 8. Check your answer against the regulator (40 min)
The Australian Energy Regulator (AER) reported **15** half-hours above $5,000/MWh in Victoria between April and June 2025 ("Electricity prices above $5,000/MWh, April to June 2025"). The AER uses the **average price over each half-hour**, so we do the same:

```sql
%sql
-- Count the half-hours whose average price was above $5,000/MWh
SELECT count(*) AS half_hours_over_5000
FROM (
  -- Inner query: average the six 5-minute prices in each half-hour
  SELECT market_day, half_hour, avg(price) AS avg_price
  FROM workspace.grid.silver_price_demand
  WHERE region = 'VIC1' AND market_day BETWEEN '2025-04-01' AND '2025-06-30'
  GROUP BY market_day, half_hour
)
WHERE avg_price > 5000;
```

![The step 8 result table: half_hours_over_5000 = 15, the same as the AER report](img/day-01/07-aer-match.png)

**Check it worked:** 15. If you get a different number, check step 6: most often the interval-end rule (00:00 belongs to the day before) is missing.

**Why this matters:** a pipeline can run without errors and still be wrong. Comparing with a number someone else published is how you know it's right.

### On your own server (optional, 30 min)
*Needs the Day 0 virtual machine. Skip it if you didn't do Day 0.*

Today Databricks ran Spark for you: it chose the machines, installed Spark and Delta Lake, and started and stopped them. That is a **managed** service. On your Day 0 VM you installed all of that yourself: **self-managed**. Run the same pipeline there and check you get the same answer.

1. Connect to the VM (Day 0, step 5), then on the VM:

If you built the VM with the setup script (Day 0, step 8), Git and the course code are already there: start at `cd`.

```bash
# Install Git on the VM (the setup script already did this)
sudo apt install -y git

# Download the course code (the setup script already did this; it holds the same cleaning rules as your notebook)
git clone https://github.com/choiruzain/energy-insight-lakehouse-course.git

# Go into the course folder
cd ~/energy-insight-lakehouse-course

# Download the same three months of AEMO data for Victoria
~/spark/bin/python scripts/download_data.py

# Build Bronze, Silver and Gold as Delta tables on the VM, using at most 512 MB for Spark
PYSPARK_SUBMIT_ARGS="--driver-memory 512m pyspark-shell" ~/spark/bin/python local/run_pipeline.py
```

**Check it worked:** the last lines show the row counts (Bronze = Silver + rejected), the five most expensive days, and **"ours 15, AER 15"** then **MATCH**: the same answer as your Databricks notebook.

![The pipeline's last lines on the VM: bronze 26208, silver 26208, rejected 0, gold 91; the top 5 days with 2025-06-12 first at 17500; "ours 15, AER 15" and MATCH](img/day-01/08-vm-match.png)

**It's slow on the Micro: about 10 minutes, and silent for most of them.** The first run also downloads Delta Lake's Java libraries (the long `downloading … SUCCESSFUL` list), about 90 MB. Then Spark goes quiet while it writes the four tables and counts them. If you think it's stuck, open a second SSH window and run `top`: if `java` is using the CPU, it's working. A high **st** (steal) value means Oracle is giving the free VM only a small share of a real processor.

| | Databricks (managed) | Your VM (self-managed) |
|---|---|---|
| Cloud model | **PaaS** (Platform as a Service): everything provided | **IaaS** (Infrastructure as a Service): bare Linux VM |
| Who installs Spark and Delta Lake | Databricks (ready when you sign in) | You, from scratch (Day 0) |
| Where the tables live | Unity Catalog: `workspace.grid.…`, found by name | Folders on the VM's disk (`data/lakehouse/…`) |
| How you run SQL | `%sql` notebook cell or SQL Editor | `spark.sql("...")` inside a Python script |
| Who starts and stops the machines | Databricks, when you run a cell | You |
| What you pay | $0 in Free Edition, limited | $0 on Always Free, 1 GB |

Using the VM now and then also stops Oracle reclaiming it as idle.

### 9. Save your notebook to GitHub (30 min)
1. Notebook menu → **File** → **Export** → **Source file**. Your browser saves a `.py` file in Downloads, named after your notebook. Not **HTML**: that one holds your outputs, not just your code.
2. In the terminal, run these one at a time.

```bash
# Go to your repository folder from step 0e
cd ~/Documents/energy-insight-lakehouse-work
```

**Check it worked:** run

```bash
pwd
```

You should see a path ending in `energy-insight-lakehouse-work`.

```bash
# Find the exported notebook in Downloads
ls -t ~/Downloads/*.py | head -3
```

Windows (PowerShell): `Get-ChildItem ~/Downloads/*.py | Sort-Object LastWriteTime -Descending | Select-Object -First 3`

**Check it worked:** the top line is your notebook, e.g. `day01_lakehouse.py`. If it has another name, use that name in the next command.

```bash
# Move it into notebooks/, with the course's name for it (it replaces the starter copy)
mv ~/Downloads/day01_lakehouse.py notebooks/day01_lakehouse.py
```

Windows (PowerShell): `Move-Item ~/Downloads/day01_lakehouse.py notebooks/day01_lakehouse.py -Force`

**Check it worked:** run

```bash
ls notebooks
```

You should see `day01_lakehouse.py`.

```bash
# Look for keys, tokens and workspace addresses
grep -n -i -E "token|password|dapi" notebooks/*.py

# Look for workspace addresses and email addresses
grep -n -i -E "databricks.com|@[a-z0-9.-]+[.]com" notebooks/*.py
```

Windows (PowerShell): use `Select-String` in place of `grep`, for example `Select-String -Pattern "token|password|dapi" -Path notebooks/*.py`, and the same for the second pattern.

**Check it worked:** both print **nothing**. If a line appears, delete that text from the file, then run both again.

```bash
# See what changed: the new file shows as ??
git status -s
```

**Check it worked:** one line about `notebooks/day01_lakehouse.py`. It starts with `M` (changed) if your copy replaced the one that came with the course template, or `??` (new) if there was none.

```bash
# Stage the file
git add notebooks/day01_lakehouse.py

# Save it as a commit, with a message saying what you built
git commit -m "Day 1: Bronze, Silver and Gold for Victoria"

# Send it to GitHub
git push
```

**Check it worked:** run

```bash
git status
```

You should see **Your branch is up to date with 'origin/main'**.

3. On GitHub, open your repository → click the **commits** link (the clock icon) → open your Day 1 commit → copy the address from the browser. That's your **proof link**. It looks like `https://github.com/YOUR-USERNAME/energy-insight-lakehouse-work/commit/` followed by a long code.

**Check it worked:** the proof link opens in a private browser window, where you're not signed in.

### 10. Close the day (1 hour)
1. Put your screenshots in `notes/day-01/` in your repo. Before adding each one, check it shows **no** email, workspace address, account ID or token. Crop or blur if it does.
2. Write `notes/day-01/notes.md`: what surprised you, what went wrong and how you fixed it.
3. Save the notes to GitHub, one command at a time:

```bash
# Stage the notes and screenshots
git add notes/day-01
```

```bash
# Save them
git commit -m "Day 1: notes"
```

```bash
# Publish them
git push
```

4. Close your Day 1 Issue with a comment in this form:

```
Proof: <commit link>
Built: <1-2 lines>
Learned: <3-5 sentences in your own words>
```

To get the commit link: open your repository on GitHub, click **Commits** (above the file list), click the newest commit, and copy the address from the address bar.

## Clean up and cost
- Nothing to delete: serverless compute stops by itself when idle.
- Cost: **$0**. Free Edition has a daily compute limit; today uses a small part of it.
- Keep the notebook and the tables. Day 2 builds on them.

## What I learned
*(Write this yourself at the end of the day: 3–5 sentences. Prompts: What is the difference between saving files to a path and saving a table by name? Why keep rejected rows instead of dropping them? Why did the AER check need half-hour averages?)*

## Check your understanding
**"How do you know your pipeline is correct?"**
A good answer, from today's work: every raw row is accounted for (Bronze = Silver + Rejected, each rejection with a reason); the business rule is written down and tested (AEMO labels intervals by their end, so midnight belongs to the day before); and the output is checked against an outside published number (15 half-hours above $5,000, as in the AER report).
