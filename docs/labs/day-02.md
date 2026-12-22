# Day 2 · Bronze ingestion with Auto Loader

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours.

**Where this fits in the case** — Compare Victoria's $17,500/MWh spike on 12 June 2025 with prices across all five regions using the data you load today.

Choiru checked Steps 1 to 7. The optional server exercise has not been run.

## Goal
Load a year of AEMO files into a new Bronze Delta table. Prove a second run adds nothing, then use table history to read an earlier version.

## Skills this proves
- **Production-style pipelines** — use Auto Loader to load only new files across all five regions.
- **Batch and incremental ingestion** — compare two runs using a checkpoint.
- **Delta Lake** — trace rows to files and query an earlier version.
- **Testing** — check the saved Bronze schema locally with pytest.

## Builds on what you know
If you've stored files in object storage (Amazon S3, Azure Blob): Auto Loader watches a volume like a bucket and loads only the new files.

## Before you start
- Day 0 and Day 1 finished, and your repository cloned (Day 1, step 0).
- Cost today: **$0**.

## Steps

### 1. Download 12 months of price and demand for the five NEM regions into the `raw` volume (30 min)
Day 1 used three files for one state. Today you need 12 months for all five regions of the National Electricity Market (NEM): **60 files**, about 23 MB.

They go in their own folder, `raw/price_demand`. If you put them straight into `raw`, Day 1's notebook would also pick up the new Victorian files, and its counts would change.

**1a. Create the notebook.** In your workspace folder, create a notebook named `day02_autoloader` and connect it to **Serverless**, as on Day 1.

**1b. Make the folder.** In the first cell:

```python
# The folder for today's files, inside Day 1's volume
FOLDER = "/Volumes/workspace/grid/raw/price_demand"

# Make the folder (no error if it already exists)
dbutils.fs.mkdirs(FOLDER)
```

**Check it worked:** the output is `True`.

![Creating the price_demand folder returns True](img/day-02/01b-folder.png)

**1c. Download the files.** New cell. It takes a few minutes:

```python
# os checks which files exist; requests fetches web pages
import os
import requests

# Where the files come from
BASE = "https://www.aemo.com.au/aemo/data/nem/priceanddemand/"

# Twelve months: July 2024 to June 2025
MONTHS = [f"2024{m:02d}" for m in range(7, 13)]
MONTHS += [f"2025{m:02d}" for m in range(1, 7)]

# The five NEM regions
REGIONS = ["NSW1", "QLD1", "SA1", "TAS1", "VIC1"]

for month in MONTHS:
    for region in REGIONS:
        name = f"PRICE_AND_DEMAND_{month}_{region}.csv"
        path = f"{FOLDER}/{name}"

        # Skip a file you already have, so the cell is safe to run again
        if os.path.exists(path):
            continue

        # Download the file (wait up to 60 seconds)
        data = requests.get(BASE + name, timeout=60,
                            headers={"User-Agent": "Mozilla/5.0"}).content

        # Stop if AEMO sent something other than the expected CSV
        assert data.startswith(b"REGION,SETTLEMENTDATE"), name

        # Save it in the folder, exactly as downloaded
        with open(path, "wb") as f:
            f.write(data)
    print(month, "done")
```

If it stops partway, run it again: it skips the files you already have.

**Check it worked:** 12 lines, from `202407 done` to `202506 done`.

![All 12 months from July 2024 to June 2025 marked done](img/day-02/01c-months.png)

**1d. Count the files and rows.** New cell:

```python
# Count the files in the folder
print(len(os.listdir(FOLDER)), "files")

# Count the rows in all of them
print(spark.read.csv(FOLDER, header=True).count(), "rows")
```

**Check it worked:** you should see **60 files** and **525600 rows**: 365 days × 288 five-minute intervals a day × 5 regions.

![The folder contains 60 files and Spark counts 525600 rows](img/day-02/01d-counts.png)

### 2. Load the five regions into Bronze (1 hour 30 min)

Wait until step 1 gives both expected counts. Stay in `day02_autoloader`. Use a new Python cell for each block. Leave Day 1's tables as they are.

**2a. Give Auto Loader a place to remember its work.** The schema folder records the column names and types. The checkpoint records which files the stream has processed. Both sit beside `price_demand`, outside the folder being read.

```python
# Set the folder again, in case Databricks restarted since step 1
FOLDER = "/Volumes/workspace/grid/raw/price_demand"

# Use a separate table and state for this stream
from pyspark.sql import functions as F

TABLE = "workspace.grid.bronze_nem"
STATE = "/Volumes/workspace/grid/raw/day02_state"
COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]
```

**2b. Define the load.** Day 1 read the whole batch each time. Auto Loader uses `cloudFiles` to find new files. Leave CSV type inference off so even prices and dates stay as text. We'll check and convert them in Silver.

```python
# Define the job once so both runs use exactly the same settings
def load_bronze():
    # Read the header and remember the CSV schema
    raw = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("cloudFiles.schemaLocation", STATE + "/schema")
        .option("cloudFiles.inferColumnTypes", "false")
        .option("header", "true")
        .load(FOLDER)
    )

    # Keep the five fields, the file name and the time we loaded it
    bronze = raw.select(
        *COLUMNS,
        F.col("_metadata.file_name").alias("source_file"),
        F.current_timestamp().alias("loaded_at"),
    )

    # Append the available data, then wait for the stream to finish
    query = (
        bronze.writeStream.format("delta")
        .outputMode("append")
        .option("checkpointLocation", STATE + "/checkpoint")
        .trigger(availableNow=True)
        .toTable(TABLE)
    )
    query.awaitTermination()
```

**2c. Run it.** The serverless trigger `availableNow` processes what's available at the start, in one or more batches, then stops. A file that arrives later waits for the next run.

```python
# Start the first load
load_bronze()
```

**Check it worked:** run this cell after the load finishes.

```python
# Count distinct file names and all rows in the saved table
def totals():
    return spark.table(TABLE).agg(
        F.countDistinct("source_file").alias("files"),
        F.count("*").alias("rows"),
    ).first()

# Check the totals and inspect one row from each region
before = totals()
print(before.files, before.rows)
display(spark.table(TABLE).dropDuplicates(["REGION"]))
```

You should see **60 525600** and five regions. Find VIC1. The file name tells you where the reading came from. Compare `loaded_at` with `SETTLEMENTDATE`. Which one tells you when the electricity was traded?

![Databricks shows 60 files, 525600 rows and one row for each of the five regions](img/day-02/02-write-the-auto-loader.png)

### 3. Prove the second run added nothing (45 min)

If Databricks restarted since Step 2, run 2a, 2b and the totals cell once to restore `before` before the second load. Skip the 2c load.

Leave the files alone. Run this while you're the only writer. Don't change the checkpoint or re-run the cell that saved `before`.

```python
# Run the same load against the same 60 files
load_bronze()
```

**Check it worked:** compare the saved totals.

```python
# Measure what the second run added
after = totals()
print(after.files - before.files, "new files")
print(after.rows - before.rows, "new rows")
assert tuple(before) == tuple(after) == (60, 525600)
```

You should see **0 new files** and **0 new rows**. The checkpoint already lists all 60 files. Counting names alone could miss a second copy of every row. The row count rules that out because this stream only appends.

![The totals comparison shows 0 new files and 0 new rows](img/day-02/03-run-it-twice-and.png)

### 4. Read an older Delta version (1 hour)

A run with no new files may leave the version unchanged. We'll add one test row with a name no AEMO file uses. Work through the clean-up before moving on.

```python
# Show recent writes and remember the latest version before the test
history = spark.sql(f"DESCRIBE HISTORY {TABLE}")
display(history.select("version", "timestamp", "operation").limit(5))
old = history.select("version").first()[0]
print("Keep version", old)
```

**Check it worked:** you should see the latest version beside `Keep version`. In this run it was **2**, but your number may differ. The second load added no version because it had nothing to write.

![Delta history shows two streaming updates after table creation and prints Keep version 2](img/day-02/04a-history-before.png)

Write down your version number. Run the next cell once.

```python
# Add just one marked row, leaving all five AEMO fields empty
spark.sql(f"""
    INSERT INTO {TABLE} (source_file, loaded_at)
    VALUES ('__day02_demo__', current_timestamp())
""")
```

```python
# Read the earlier snapshot and today's table side by side
display(spark.sql(f"""
    SELECT 'before' AS snapshot, count(*) AS rows_seen
    FROM {TABLE} VERSION AS OF {old}
    UNION ALL
    SELECT 'now', count(*) FROM {TABLE}
"""))
```

You should see **before 525600** and **now 525601**. Take a screenshot. Time travel reads an earlier snapshot. It leaves the latest version in place.

![The earlier snapshot has 525600 rows and the current table has 525601](img/day-02/04-show-delta-history-and.png)

```python
# Remove only the demonstration row, even if you inserted it twice
spark.sql(f"DELETE FROM {TABLE} WHERE source_file = '__day02_demo__'")
```

If you stopped after the insert, run step 2a again and the delete cell above. Skip the insert.

**Check it worked:** run

```python
# Verify the restored count and show the latest operations
assert spark.table(TABLE).count() == 525600
print("525600 rows")
display(spark.sql(f"DESCRIBE HISTORY {TABLE}")
        .select("version", "operation").limit(5))
```

You should see **525600 rows** and a **DELETE** above the write. Save the history too. Removing the test row creates another version.

![The count is back to 525600 rows and version 4 DELETE appears above version 3 WRITE](img/day-02/04c-history-after.png)

### 5. Save the notebook and test the Bronze schema (1 hour 30 min)

**5a. Capture the real schema.** Run one last notebook cell.

```python
# Print the saved column names and types as one line of JSON
import json

print(json.dumps(spark.table(TABLE).dtypes))
```

You should see seven pairs. Copy the complete line including the outer brackets. It contains no market rows.

**5b. Save your work.** Choose **File → Export → Source file** as on Day 1. On your computer, open a terminal. Use your Day 1 folder if your clone lives elsewhere.

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Check the branch and look for unfinished changes
git status -sb
```

You should see a clean `main` tracking `origin/main`. If you see other edits, finish those separately first.

```bash
# Start a branch for today
git switch -c day-02
```

```bash
# Copy the downloaded source without overwriting an existing copy
cp -n ~/Downloads/day02_autoloader.py notebooks/
```

Windows (PowerShell): `if (-not (Test-Path notebooks/day02_autoloader.py)) { Copy-Item ~/Downloads/day02_autoloader.py notebooks/ }`

In your editor, paste the JSON line into `tests/bronze_schema.json` and save. Create `tests/test_bronze_schema.py` beside it with this code.

```python
# Read the file beside this test, wherever pytest starts
import json
from pathlib import Path


def test_bronze_schema():
    # Load the schema captured from the table
    path = Path(__file__).with_name("bronze_schema.json")
    actual = json.loads(path.read_text())

    # Check names, order and types, including the two extra columns
    assert actual == [
        ["REGION", "string"],
        ["SETTLEMENTDATE", "string"],
        ["TOTALDEMAND", "string"],
        ["RRP", "string"],
        ["PERIODTYPE", "string"],
        ["source_file", "string"],
        ["loaded_at", "timestamp"],
    ]
```

This checks a saved snapshot offline. Refresh the JSON from the notebook whenever you change the ingestion code. If the test fails, compare the first difference with step 2.

**5c. Run the test locally.** If your work repo already has a Python environment with pytest, skip the next two commands.

```bash
# Create a local Python environment
python3 -m venv .venv
```

```bash
# Install the test runner
.venv/bin/python -m pip install pytest
```

```bash
# Run just today's test
.venv/bin/python -m pytest -q tests/test_bronze_schema.py
```

You should see **1 passed**. Save a screenshot.

**5d. Publish the three files.** Read the exported source first. Check for email addresses, workspace links, account IDs and keys. Keep private details out of Git. Follow the Git guide, one command at a time.

```bash
# Stage only the notebook, schema and test
git add notebooks/day02_autoloader.py tests/bronze_schema.json \
    tests/test_bronze_schema.py
```

```bash
# Review the staged files, including new ones
git diff --cached
```

You should see only those three files. Press **q** to return if needed. Stop if you see anything private.

```bash
# Record the load and the schema check
git commit -m "Day 2: Load new NEM files and check the Bronze schema"
```

```bash
# Publish the branch
git push -u origin day-02
```

**Check it worked:** run

```bash
# Check the branch on GitHub matches your local branch
git status -sb
```

You should see `day-02...origin/day-02` with no commits ahead or behind. On GitHub, open a pull request from `day-02` into `main`. Review **Files changed** and wait for any checks to pass. Merge as in the Git guide. Keep the branch for now.

![Pull request 2 marked Merged, from day-02 into main](img/day-02/05-commit-the-ingestion-code.png)

### 6. Record the proof and explain the result (30 min)

1. On GitHub, choose `main`, open **Commits** and select today's merged change. Copy the commit address.
2. Open **Issues**. If Day 2 is missing, choose **New issue**. Use this title.

```text
Day 2: Bronze ingestion with Auto Loader
```

Paste this description. Keep ticks only for work you have finished, then choose **Create**.

```markdown
- [x] Download 12 months of data for all five regions
- [x] Load 60 files into a Bronze Delta table with Auto Loader
- [x] Check the second run adds no files or rows
- [x] Show Delta history and read an older version
- [x] Save the notebook and schema test to GitHub
- [ ] Publish the notes
```

3. In the Day 2 Issue, draft a comment using the three headings in step 7. Paste the address under **Proof**.
4. Under **Built**, name the table and give your actual file and row counts for each run. Under **Learned**, explain what the checkpoint remembered and how you proved the old version still existed. Keep this draft open.

**Check it worked:** open the proof link in a private window. You should see today's change without signing in. Check the notebook, JSON and test are on `main`.

### On your own server (optional, 30 min)

Connect to the Day 0 VM. Here you'll use Delta Lake on local disk. Two tiny writes are enough to try time travel. The first run needs internet access to fetch Delta's Java libraries.

```bash
# Open a new script in your home folder
nano ~/day02_delta.py
```

Paste this script. Save with **Ctrl+O**, **Enter**, then exit with **Ctrl+X**.

```python
# Start one local Spark worker with Delta support
from tempfile import mkdtemp
from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession

builder = (
    SparkSession.builder.master("local[1]")
    .config("spark.driver.memory", "512m")
    .config("spark.sql.shuffle.partitions", "1")
    .config("spark.databricks.delta.snapshotPartitions", "1")
    .config("spark.sql.extensions",
            "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog")
)
spark = configure_spark_with_delta_pip(builder).getOrCreate()

# Make a fresh table each time, then append one row
path = mkdtemp() + "/demo"
spark.range(2).write.format("delta").save(path)
spark.range(2, 3).write.format("delta").mode("append").save(path)

# Compare the first version with the current one
table = f"delta.`{path}`"
spark.sql(f"DESCRIBE HISTORY {table}").select("version").show()
spark.sql(f"SELECT count(*) FROM {table} VERSION AS OF 0").show()
spark.sql(f"SELECT count(*) FROM {table}").show()
spark.stop()
```

**Check it worked:** run

```bash
# Use Day 0's Python environment
~/spark/bin/python ~/day02_delta.py
```

You should see versions **1** and **0**, then counts **2** and **3** (expected). The extra row belongs to version 1. Each run creates a fresh demo in the VM's temporary folder.

### 7. Close the day (1 hour)

Return to your computer and the work repository. Bring in the merged change.

```bash
# Return to your local main branch
git switch main
```

```bash
# Bring down the reviewed work
git pull --ff-only
```

```bash
# Make a folder for your evidence
mkdir -p notes/day-02
```

1. Cover private details with solid black boxes before saving screenshots here. Check every edge for names, email addresses, IP addresses, workspace links, IDs and tokens. Rotate any exposed token.
2. Write `notes/day-02/notes.md`. Include the proof link, what surprised you and how you checked the final count. Use the Git guide to publish just this folder on a new `day-02-notes` branch and merge its pull request.

> **Merge** the pull request. **Close** the Issue. On a pull request, **Close with comment** closes it without merging. If this happens, keep the branch, choose **Reopen pull request**, then merge. Only delete the branch after the merge.

3. Open the notes on GitHub. Check you can read the second run totals and the two snapshot counts. Tick the completed tasks in the Day 2 Issue. Check your draft follows this format, then choose **Close with comment**.

```
Proof: <commit link>
Built: <1-2 lines>
Learned: <3-5 sentences in your own words>
```

To get the commit link: open your repository on GitHub, click **Commits** (above the file list), click the newest commit, and copy the address from the address bar.

**Check it worked:** view the Issue again. You should see **Closed** or **Done**, the three answers and a working proof link.

![Completed Day 2 Issue with six ticked tasks, proof link, results and closure record](img/day-02/06-fill-proof-link-built.png)

## Clean up and cost
- Keep the 60 files, schema, checkpoint and Bronze table together for Day 3. Check step 4 ended at 525600 rows. Starting with an empty checkpoint could load the files again.
- Databricks Free Edition costs **$0** and has usage limits. Both loads finish on their own. Close the notebook. If you used the VM, check Spark finished and sign out.

## Sources
- Databricks [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) and *Serverless compute limitations* (Streaming limitations).
- [Auto Loader checkpoints and triggers](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/production), [CSV schema inference](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema) and [file metadata](https://docs.databricks.com/aws/en/ingestion/file-metadata-column).
- [Delta history and time travel](https://docs.databricks.com/aws/en/delta/history).

## What I learned
*(Write this yourself at the end of the day: 3–5 sentences.)*

## Check your understanding
**Why count rows as well as distinct files after the second run?**

Loading every file twice would still give 60 distinct names. The row count would double to 1051200. With the same checkpoint and unchanged files, we expect 60 names and 525600 rows after both runs.
