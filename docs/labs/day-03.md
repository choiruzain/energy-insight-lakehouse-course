# Day 3 · Silver and Gold with data quality rules

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours. 2026-12-18.

Step 1 was verified in Databricks. Check the remaining results as you go. Run one notebook cell at a time. Do not click **Run all**.

## Goal
Trace seven readings through a pipeline. Then check a full year across five regions and compare Victoria's price spikes with Day 1.

## Skills this proves
- **Lakeflow Declarative Pipelines** — build a graph from Bronze to Gold.
- **PySpark and data quality** — count rule failures and keep rejected rows.
- **SQL and safe re-runs** — use MERGE twice and compare the counts.

## Builds on what you know
Day 2 stopped the same file loading twice. Two different files can still contain the same reading. Today you check the region and interval together.

## Before you start
In your work repository on GitHub, click **Issues → New issue** now. Paste the title and checklist below. Click **Create** and record the Issue number. Tick each box as you finish.

```text
Day 3 – Check NEM readings and save price spikes
```

```text
- [ ] Trace seven practice rows and save the quality metrics
- [ ] Check a year of Silver and Gold data
- [ ] Run MERGE twice and compare Victoria with Day 1
- [ ] Merge one pull request with both files and notes
```

In Databricks click **New → Notebook**. Name it `day03_quality`, choose Python and serverless compute. Use **Shift+Enter** to run each cell. Button labels may vary in your workspace.

```python
# Check Day 2 before starting. Run one cell at a time.
grid = "workspace.grid."
print(spark.table(grid + "bronze_nem").count())
assert spark.table(grid + "bronze_nem").count() == 525600
```

**Check it worked:** You should see `525600` and no assertion error. If the count differs, stop and check the Day 2 clean-up before continuing.

![The Day 2 Bronze table has 525600 rows and the assertion passes](img/day-03/01-bronze-count.png)

## Steps

### 1. Build a Lakeflow Declarative Pipeline: Bronze to Silver to Gold

**1a.** Run this notebook cell. The two files share a reading. The last row tests a price warning.

```python
# Make seven practice rows with the Day 2 columns.
from pyspark.sql import functions as F

a = "practice_a.csv"
b = "practice_b.csv"
t = "2025/06/12 00:05:00"
rows = [
    ("VIC1", t, "5000", "80", "TRADE", a),
    ("VIC1", t, "5000", "80", "TRADE", b),
    ("VIC1", "2025/02/30 00:05:00", "5000", "80", "TRADE", a),
    ("VIC1", t, None, "80", "TRADE", a),
    ("VIC1", t, "5000", "abc", "TRADE", a),
    (None, t, "5000", "80", "TRADE", a),
    ("VIC1", "2025/06/12 00:35:00", "5100", "20000", "TRADE", a),
]
schema = (
    "REGION STRING, SETTLEMENTDATE STRING, TOTALDEMAND STRING, "
    "RRP STRING, PERIODTYPE STRING, source_file STRING"
)
practice = spark.createDataFrame(rows, schema)
practice = practice.withColumn("loaded_at", F.current_timestamp())
practice.write.mode("overwrite").saveAsTable(grid + "bronze_nem_practice")
print(spark.table(grid + "bronze_nem_practice").count())
```

**Check it worked:** You should see `7`. This counts the rows saved in `bronze_nem_practice`. The pipeline will check their quality later.

![The practice cell saves seven readings and prints 7](img/day-03/01a-practice.png)

**1b.** In your workspace folder, click **Create → ETL Pipeline**. Look just below **Markdown**.

![The Create menu shows ETL Pipeline between Markdown and Job](img/day-03/01b-create.png)

Name the pipeline `nem_quality` at the top. Look at the top right, just left of the three dots. Click **workspace.default**. Keep `workspace` as the catalogue and change the schema from `default` to `grid`.

![The red boxes mark the workspace catalogue and the default schema before the change](img/day-03/01b-catalogue-schema.png)

**Check it worked:** The top bar should show `workspace.grid`.

Click the **Settings** cog beside the three dots. In **Pipeline settings**, check that **Pipeline mode** shows **Triggered**.

![Pipeline settings with Triggered marked in red](img/day-03/01b-mode.png)

Scroll down to **Compute** and check that it shows **Serverless**. If both settings are already correct, leave them as they are.

Below **Pipeline environment**, find **Configuration** and click **Add configuration**. Leave **Add parameters** alone.

![Serverless is selected and the arrow points to Add configuration](img/day-03/01b-configuration.png)

Enter one key and value in the existing row.

| Key | Value |
|---|---|
| `nem.source_table` | `workspace.grid.bronze_nem_practice` |

![Configuration shows nem.source_table and only the beginning of the table name in the Value field](img/day-03/01b-source-table.png)

The **Value** field may hide the end of the table name. Click inside it and press **Command + Right Arrow** on a Mac to check that it ends in `_practice`.

**Check it worked:** Save your changes and reopen **Configuration**. You should see the same key and value. Return to the editor. Look just left of the three dots in the top right. You should see `workspace.grid`, the destination for the pipeline outputs. Leave the pipeline stopped for now.

![The red arrow marks workspace.grid in the top right of the nem_quality editor](img/day-03/01b-workspace-grid.png)

[Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) uses serverless compute and allows one active pipeline per type. See the [editor](https://docs.databricks.com/aws/en/ldp/multi-file-editor) and [Python configuration](https://docs.databricks.com/aws/en/ldp/parameters).

**1c.** In **transformations**, rename `my_transformation.py`. Enter `nem_quality.py` in the **Rename** box and click **Ok**.

![The Rename box shows nem_quality.py ready to confirm with Ok](img/day-03/01c-rename.png)

**Check it worked:** You should see `nem_quality.py` under **transformations**. Open it and check that the language is **Python**. Paste the whole block below into this file. Leave `tests/test_example.py` unchanged.

A materialized view stores a query result and refreshes it when the pipeline runs. Each dataset belongs to one pipeline. Leave Day 1's `silver_price_demand`, `rejected_price_demand` and `gold_daily` untouched. These views also lack Day 2's time travel. See [pipeline limitations](https://docs.databricks.com/aws/en/ldp/limitations).

```python
# Read the input selected in Settings.
from pyspark import pipelines as dp
from pyspark.sql import Window, functions as F

SOURCE = spark.conf.get("nem.source_table")
DATE = "^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$"

# Count failures without removing rows.
RULES = {
    "has_region": "region IS NOT NULL",
    "valid_date": "interval_end IS NOT NULL",
    "has_demand": "demand_mw IS NOT NULL",
    "has_price": "price IS NOT NULL",
    "not_duplicate": "NOT (reject_reason <=> 'duplicate')",
    "price_in_range": "price IS NULL OR price BETWEEN -1000 AND 17500",
}


@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
@dp.expect_all(RULES)
def checked_nem():
    # Check the date format before parsing market time.
    end = F.when(
        F.col("SETTLEMENTDATE").rlike(DATE),
        F.expr("try_cast(replace(SETTLEMENTDATE,'/','-') AS TIMESTAMP_NTZ)")
    )
    typed = spark.read.table(SOURCE).select(
        F.col("REGION").alias("region"),
        end.alias("interval_end"),
        F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
        F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
        "source_file",
    )
    # Keep the first reason in this order.
    reason = (
        F.when(F.col("region").isNull(), "missing region")
        .when(F.col("interval_end").isNull(), "bad date")
        .when(F.col("demand_mw").isNull(), "missing demand")
        .when(F.col("price").isNull(), "missing price")
    )
    # Rank valid rows separately so a broken row cannot win.
    good = F.col("reject_reason").isNull()
    window = Window.partitionBy("region", "interval_end", good).orderBy(
        "source_file", "demand_mw", "price"
    )
    return (
        typed.withColumn("reject_reason", reason)
        .withColumn("n", F.row_number().over(window))
        .withColumn(
            "reject_reason",
            F.when(good & (F.col("n") > 1), "duplicate")
            .otherwise(F.col("reject_reason")),
        )
        .drop("n")
    )


# Save failures from the complete input.
@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
def rejected_nem():
    return spark.read.table("checked_nem").where("reject_reason IS NOT NULL")


# Let the expectation count and remove failures from Silver.
@dp.materialized_view(
    table_properties={"delta.feature.timestampNtz": "supported"}
)
@dp.expect_or_drop("good_row", "reject_reason IS NULL")
def silver_nem():
    # Use the interval start, so midnight belongs to yesterday.
    start = F.expr("interval_end - INTERVAL 5 MINUTES")
    slot = F.hour(start) * 2 + F.floor(F.minute(start) / 30)
    return (
        spark.read.table("checked_nem")
        .withColumn("market_day", F.to_date(start))
        .withColumn("half_hour", slot)
    )


# Summarise each region and day.
@dp.materialized_view
def gold_daily_nem():
    return spark.read.table("silver_nem").groupBy("region", "market_day").agg(
        F.count("*").alias("intervals"),
        F.round(F.avg("price"), 2).alias("avg_price"),
        F.max("price").alias("max_price"),
        F.max("demand_mw").alias("peak_demand_mw"),
        F.count_if(F.col("price") > 5000).alias("intervals_over_5000"),
    )
```

**1d.** Check that `nem.source_table` is `workspace.grid.bronze_nem_practice`. Click **Run pipeline** and wait for completion.

If you see `DELTA_FEATURES_REQUIRE_MANUAL_ENABLEMENT` for `timestampNtz`, check the first three decorators above. The checked, rejected and Silver views all keep `interval_end` as a timestamp without a time zone. Each declares the [Delta feature](https://docs.databricks.com/aws/en/sql/language-manual/data-types/timestamp-ntz-type) in its [view properties](https://docs.databricks.com/aws/en/ldp/developer/ldp-python-ref-materialized-view). Gold keeps the date only. If the error persists, check which dataset failed in the pipeline graph before changing any tables.

**Check it worked:** You should see `checked_nem` feed both `silver_nem` and `rejected_nem`. Only Silver feeds `gold_daily_nem`.

Open **Pipeline graph**. Start at `bronze_nem_practice` and follow the arrows. All seven readings are accounted for. Two went to Silver and five to the rejected view. Gold summarised the two Silver readings for one region on one day.

![The practice pipeline checks 7 rows, sends 5 to rejected and 2 to Silver, then produces 1 daily Gold row](img/day-03/01d-graph.png)

Open **Tables**. All four green ticks mean the views refreshed successfully. **6 unmet** on `checked_nem` counts rules. The $20,000/MWh reading fails the price range check but has no rejection reason, so it stays in Silver. On `silver_nem`, **1 unmet** refers to the single rule `good_row`. That rule excluded five rows.

![Tables shows six unmet checks on checked_nem and one unmet Silver rule with five drops](img/day-03/01d-tables.png)

Open **Performance** to see how long each refresh took. Use **Tables** to check output counts. **Rows read** measures work during each refresh, so adding those numbers will not give the number of source readings.

![Performance shows four successful refreshes with durations and rows read](img/day-03/01d-performance.png)

### 2. Add expectations for missing values, duplicates, bad dates and price range

**2a.** Find `RULES` in the file you just added. An expectation tests each row and tells the pipeline what to do if the test fails.

| Action | Result |
|---|---|
| Warn | Count the failure and keep the row. |
| Drop | Count the failure and leave the row out of this output. |
| Fail | Stop the update on a failed rule. |

`expect_all` warns. The null-safe comparison `<=>` gives a definite answer even when there is no reason. A missing price fails only the presence check for price. The range check lets nulls pass.

**2b. Inspect the practice run.** Open **Jobs & Pipelines → nem_quality**. Under **Run**, choose the completed practice run. You can inspect its results without running the pipeline again.

![The nem_quality run selector shows Completed](img/day-03/02-run.png)

Click **Tables** below the graph. Find the row named `checked_nem`.

![The Tables tab with checked_nem in the Name column](img/day-03/02-tables.png)

Follow that row across to the **Expectations** column. Click the blue **6 unmet** link. Six rules each found at least one problem.

![The blue 6 unmet link in the Expectations column](img/day-03/02-unmet.png)

In the **Expectations** panel, select **Failures only**. Read one line at a time. For example, `has_demand` failed for the reading with missing demand. One out of seven is **14.3%**.

![All seven rows were written, none dropped and each of six ALLOW rules has one failed record](img/day-03/02-rules.png)

**Check it worked:** You should see **Written 100% (7)** and **Dropped 0% (0)**. Each rule shows **ALLOW**. The pipeline records the failure and keeps the reading in `checked_nem`. A reading can fail several rules, so adding failure counts does not tell you how many rows to reject.

**2c. Compare Silver.** Stay in the same `nem_quality` pipeline. Close the expectations panel with **×**. In **Tables**, find the `silver_nem` view and click **1 unmet** in its row.

**Check it worked:** You should see **Written 28.6% (2)** and **Dropped 71.4% (5)**. The **1** in **1 unmet** counts rules. Five readings failed that one rule, `good_row`.

![Silver shows two rows written and five dropped by the good_row rule](img/day-03/02-silver.png)

`ALLOW` kept all seven readings in `checked_nem`. In Silver, `DROP` excludes readings with a rejection reason. The pipeline keeps those five readings in `rejected_nem`. The $20,000/MWh reading triggers a price warning but has no rejection reason, so it stays in Silver. Save the practice results before changing the source. See [Databricks expectations](https://docs.databricks.com/aws/en/ldp/expectations).

The [AER, State of the energy market 2025](https://www.aer.gov.au/system/files/2025-08/State%20of%20the%20energy%20market%202025%20-%20Chapter%202%20-%20National%20Electricity%20Market.pdf), chapter 2, gives the 2024–25 floor of −$1,000/MWh and cap of $17,500/MWh. The cap rose to $20,300 on 1 July 2025. Update the rule for later data. The 60 local files ranged from −$1,000 to $17,500, with 89,002 valid negative prices and none outside the range.

### 3. Keep rejected rows in their own table with the reason

**3a.** A quarantine table keeps rejected readings for investigation. Drop alone gives a count. Save failures from the complete checked input before filtering Silver. These are parallel branches, so neither relies on the other finishing first.

**How does the notebook get the pipeline results?** The pipeline reads the source named by `nem.source_table` and saves its views in `workspace.grid`. For example, the function `silver_nem()` in `nem_quality.py` defines the view `workspace.grid.silver_nem`.

Return to the `day03_quality` notebook. In the next cell, `spark.table(grid + n)` opens each saved view by name. When `n` is `silver_nem`, Spark reads `workspace.grid.silver_nem`. Running this cell checks the saved results without starting the pipeline again.

```python
# Set the destination again in case the notebook session restarted.
grid = "workspace.grid."

# After the practice update, account for every row.
def reconcile():
    names = ["checked_nem", "silver_nem", "rejected_nem"]
    checked, silver, rejected = [spark.table(grid + n).count() for n in names]
    print(checked, silver, rejected)
    assert checked == silver + rejected
    return checked, silver, rejected


assert reconcile() == (7, 2, 5)
spark.table(grid + "rejected_nem").groupBy("reject_reason").count().show()
spark.table(grid + "silver_nem").select("source_file", "price").show()
```

**Check it worked:** You should see 7 checked, 2 Silver and 5 rejected. Look for one each of bad date, missing demand, missing price, missing region and duplicate. The $80 reading from practice_a.csv wins by filename. The other survivor is $20,000. Capture this result now.

![Each of five rejection reasons occurs once. Silver keeps the $80 and $20,000 readings from practice_a.csv.](img/day-03/03a-reconcile.png)

**3b.** In **Settings → Configuration**, change `nem.source_table` to `workspace.grid.bronze_nem`. Save and check that the value no longer ends in `_practice`. Click **×** beside **YAML** to close **Pipeline settings**.

![The red box marks the close button at the top right of Pipeline settings](img/day-03/03b-settings.png)

The example shows a warning under **Test paths**. This is a separate setting from the Bronze source. If the run fails with this warning, check the test folder under **Configure paths**.

Back in the pipeline editor, click the blue **Run pipeline** button at the top right. Leave the dropdown closed.

![The blue Run pipeline button in the editor toolbar](img/day-03/03b-run.png)

If the status shows **Waiting for resources**, the update has already started. Leave it running. Wait for **Completed** before checking the results.

![The nem_quality update is in progress and waiting for resources](img/day-03/03b-wait.png)

Check the first node in the completed graph. It should now show `bronze_nem`. In **Tables**, all six checks on `checked_nem` passed, as did the Silver rule. The run rejected zero readings. The display rounds the checked and Silver counts to **526K** and Gold to **1.8K**. Use the notebook to check the exact counts.

![Completed pipeline from bronze_nem to Silver and daily Gold, with all seven expectations met and zero rejected rows](img/day-03/03b-graph.png)

**Check it worked:** Return to the `day03_quality` notebook. Run this as Cell 4. It works after a session restart. Skip Cell 3 because its assertion expects seven practice rows.

```python
# Read the saved views and print exact counts
grid = "workspace.grid."
names = ["checked_nem", "silver_nem", "rejected_nem"]

counts = [spark.table(grid + name).count() for name in names]
print(*counts)

# Verify the expected real-data counts
assert counts == [525600, 525600, 0]

# Read the Gold materialised view
gold = spark.table(grid + "gold_daily_nem")

# Count days by region and number of intervals
gold.groupBy("region", "intervals").count().show()

# Verify the total number of Gold rows
days = gold.count()
print(days, "Gold rows")
assert days == 1825

# Verify every day contains 288 intervals
assert gold.where("intervals <> 288").count() == 0
```

You should see 525600, 525600 and 0. Each of five regions should have 365 days of 288 intervals, giving 1825 Gold rows.

![Cell 4 confirms 525600 checked and Silver rows, zero rejected and 1825 Gold rows across five regions with 365 days of 288 intervals each](img/day-03/03b-counts.png)

### 4. Use MERGE so re-running the pipeline does not duplicate rows

**4a.** An idempotent operation is safe to re-run with unchanged input. Refreshing the views already recalculates results without appending copies. Use [MERGE](https://docs.databricks.com/aws/en/delta/merge) in the notebook for a Delta table you maintain yourself. For change feeds inside pipelines use AUTO CDC.

```python
# Create the target only after checking the real input.
assert spark.table(grid + "silver_nem").count() == 525600

spark.sql("""
CREATE TABLE IF NOT EXISTS workspace.grid.price_spikes (
    region STRING, market_day DATE, half_hour BIGINT,
    avg_price DOUBLE
) USING DELTA
""")
```

**Check it worked:** You should see a green tick. Stop if the assertion fails. `DataFrame[]` is the result of the create command. It does not tell you how many rows are in the table. If the table already exists, `IF NOT EXISTS` leaves it unchanged.

![Cell 5 shows green ticks for the Silver count check and the command to create price_spikes](img/day-03/04a-create.png)

**4b.** Run this same cell twice. Each key identifies one half-hour. Insert new keys and update only changed averages. Read the inserted and updated counts after each run.

```python
# Run this cell twice. Average decimal prices for repeatable sums.
assert spark.table(grid + "silver_nem").count() == 525600

display(spark.sql("""
MERGE INTO workspace.grid.price_spikes AS t
USING (
    SELECT region, market_day, half_hour,
           CAST(avg(CAST(price AS DECIMAL(20,8))) AS DOUBLE) AS avg_price
    FROM workspace.grid.silver_nem
    GROUP BY region, market_day, half_hour
    HAVING avg_price > 5000
) AS s
ON t.region = s.region
AND t.market_day = s.market_day
AND t.half_hour = s.half_hour
WHEN MATCHED AND t.avg_price <> s.avg_price
    THEN UPDATE SET avg_price = s.avg_price
WHEN NOT MATCHED THEN INSERT *
"""))
```

**First run:** With an empty target, you should see 154 affected rows and 0 updates. This statement can only insert or update rows, so all 154 were inserts. Scroll right to see `num_inserted_rows`.

![The first MERGE shows 154 affected rows and zero updated rows](img/day-03/04b-first-merge.png)

**Second run:** Run Cell 6 again without changing the code or the data. You should see zero in all four columns. The first run inserted 154 rows. On the second run, every half-hour already had the same average price, so the table stayed unchanged. This is idempotency.

![The second MERGE reports zero affected, updated, deleted and inserted rows](img/day-03/04b-second-merge.png)

**Check it worked:** Compare half-hour averages above $5,000/MWh with Day 1. Gold counts five-minute intervals, so use Silver here.

```python
# Compare the year with the Victorian quarter from Day 1.
spikes = spark.table(grid + "price_spikes")
spikes.groupBy("region").count().orderBy("region").show()
print(spikes.count())
vic = spikes.where("region = 'VIC1'").where(
    "market_day BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'"
)
print(vic.count())
assert spikes.count() == 154 and vic.count() == 15
```

You should see NSW1 45, QLD1 23, SA1 48, TAS1 13 and VIC1 25. Expect 154 overall and 15 in Victoria from April to June 2025, matching the AER figure.

![Cell 7 shows all five regional counts and a green tick for the assertion checking 154 overall and 15 in Victoria for April to June](img/day-03/04b-regions.png)

VIC1 has 25 qualifying half-hours across the full year. The date filter narrows that to 15 for the three months checked on Day 1.

### 5. Screenshot the pipeline graph with quality metrics

**5a.** Open **Jobs & Pipelines → nem_quality**. Select the real update and capture the graph. Repeat Step 2b and capture the metrics separately if needed.

**5b.** Compare with the practice capture. Black out names, emails, IDs, addresses, workspace URLs and tokens. Inspect each image at full size.

**Check it worked:** You should see both branches and zero real price range failures. Keep the practice screenshot showing five drops alongside it.

If you saved the earlier screenshots, use the completed graph and **Tables** panel from Step 3b alongside the Silver results from Step 2c. The practice run dropped five readings. The real run met all six checks and the Silver rule, with zero rejected readings.

### 6. Fill proof link, built and learned

**6a.** In Terminal start from your up-to-date work repository on main. Stop if there are unrelated changes.

```bash
# Open your work repository.
cd ~/Downloads/12-Projects/energy-insight-lakehouse-work
```

```bash
# Check the branch and working files.
git status
```

```bash
# Use one branch for code and evidence.
git switch -c day-03
```

```bash
# Prepare the evidence folder.
mkdir -p notes/day-03
```

**6b.** Copy the tested pipeline file to `notebooks/nem_quality.py`. In the notebook choose **File → Export → Source** and save as `notebooks/day03_quality.py`. Check both files for private details. Save the redacted captures and `notes.md` in `notes/day-03/`. Record actual counts, any surprise and how you fixed it. Use a relative link to your graph.

```text
Proof: [Graph](graph.png)
Built: <what you built and checked>
Learned: <three to five sentences in your own words>
```

**6c.** Name the graph `graph.png`. Review the files before publishing.

```bash
# Stage both sources and the notes.
git add notebooks/{nem_quality,day03_quality}.py notes/day-03
```

```bash
# Check the staged file list.
git diff --cached --stat
```

You should see only the two sources and Day 3 notes and images.

```bash
# Save one commit.
git commit -m "Check NEM readings and merge price spikes"
```

```bash
# Publish the branch.
git push -u origin day-03
```

```bash
# Open one pull request.
gh pr create --base main --fill
```

**Check it worked:** Copy the pull request link and open **Files changed**. Check both sources, the notes and the graph link.

### 7. Close the day

**7a.** Wait for checks. Stop if any fail.

```bash
# Watch the pull request checks.
gh pr checks --watch
```

You should see passing checks.

```bash
# Merge the reviewed pull request.
gh pr merge --merge
```

**7b.** Merge is for pull requests. Close is for Issues. Tick the completed boxes in the Issue.

First, find the two values you need. Run these from your work repository, still on today's branch:

```bash
# List your Issues and note today's number (the first column)
gh issue list --state all
```

```bash
# Print the proof link
echo "$(gh pr view --json url -q .url)"
```

If `gh issue list` shows no Issue for today, create it first with `gh issue create`.

```bash
# Close the Issue with evidence.
gh issue close NUMBER --comment 'Proof: <pull request URL>
Built: <your results>
Learned: <your reflection>'
```

Put your real number in place of `NUMBER` and your link in place of the text in `< >`. If you leave the word `NUMBER`, GitHub answers `invalid issue format: "NUMBER"` and nothing is closed.

**Check it worked:** On GitHub look for **Merged** on the pull request and **Closed** on the Issue. Follow the proof link.

## Clean up and cost
Free Edition costs $0. Keep the pipeline and all real tables for Day 4. Confirm the configuration still points to `workspace.grid.bronze_nem`. Only after the real run, run this final cell.

```python
# Only after the real update, remove the practice input.
assert spark.table(grid + "silver_nem").count() == 525600
spark.sql("DROP TABLE IF EXISTS workspace.grid.bronze_nem_practice")
```

You should see no error. Leave the pipeline in place.

## What I learned
Write three to five sentences about the warning you kept, the rows you rejected and what the second MERGE proved.

## Check your understanding
**Why save a row that Silver drops?**

The drop count tells you how many readings failed. The quarantine table gives you the reason and source file so you can trace the original in Bronze and investigate it.
