# Day 4 · Gold model, dashboard and scheduled job

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours.

**Where this fits in the case** — Show the price spikes on one page, and know when the pipeline stops being trustworthy.

All steps were checked in Databricks Free Edition on 22 December 2026. Your times and file counts may differ a little.

## Goal
Add a monthly Gold table, prove a speed-up with numbers, build a dashboard with three charts, and schedule the pipeline as a Job that emails you if a check fails.

## Skills this proves
- **Data modelling** — three Gold tables, each with a clear grain (one row per what).
- **Optimise** — liquid clustering and `OPTIMIZE`, measured before and after.
- **Databricks SQL** — a dashboard built from SQL datasets.
- **Jobs** — the pipeline and a check run in order, on a paused schedule.
- **Monitoring** — a failure email and a missing-day check.

## Builds on what you know
If you've run code on a schedule with serverless functions (AWS Lambda, Azure Functions): a Databricks Job runs the whole pipeline on a schedule, with retries, run history and alerts built in.

## Before you start
- Day 3 finished: `nem_quality` ran on the real data, and `price_spikes` has 154 rows.
- Create today's Issue, inside your work repository folder: `gh issue create --title "Day 4: Gold model, dashboard and scheduled job" --body "What I build today"`.
- Cost today: **$0** on Free Edition. Keep the schedule **Paused**.

## Steps

### 1. Design Gold tables: daily price by region, peak demand, price spikes (45 min)

**1a. Download the notebook files.**
1. Open `https://github.com/choiruzain/energy-insight-lakehouse-course` in your browser.
2. Click the folders in turn: **docs** → **labs** → **solutions** → **day-04**.
3. Click `day04_gold.py`, then the **Download raw file** button (a down arrow, top right of the code). The file is saved to your **Downloads** folder.
4. Go back and do the same for `day04_check.py`. You'll need it in step 4.

**1b. Import it into Databricks.**

![The Workspace page: 1 Workspace in the left menu, 2 the three-dot button next to Share, 3 Import](img/day-04/01a-home-import.jpg)

1. In the left menu, click **Workspace**. Your **Home** folder opens. It's the one named after your sign-in address.
2. Click the **⋮** button next to **Share**, at the top right.
3. Click **Import**.

![The Import dialog: 1 the drop area, 2 the Import button](img/day-04/01b-import-dialog.jpg)

4. Keep **File** selected. **Target folder** is your Home folder, so the notebook lands next to your Day 1 notebook.
5. Drag `day04_gold.py` from Downloads into the box (1), or click **browse** and pick it.
6. Click **Import** (2).

**Check it worked:** `day04_gold` appears in the Home list with a notebook icon. Click it to open it. At the top right, click **Connect** and choose **Serverless**.

**1c. Run the first cell.** Click inside the first code cell and press **Shift + Enter**.

```python
# 1b Build the third Gold table: one row per region and month
spark.sql(f"""
CREATE OR REPLACE TABLE {grid}gold_monthly_nem AS
SELECT region,
       date_trunc('month', market_day) AS month,
       round(avg(avg_price), 2) AS avg_price,
       max(max_price) AS max_price,
       max(peak_demand_mw) AS peak_demand_mw,
       sum(intervals_over_5000) AS intervals_over_5000
FROM {grid}gold_daily_nem
GROUP BY region, date_trunc('month', market_day)
""")
monthly = spark.table(grid + "gold_monthly_nem")
print(monthly.count(), "monthly rows")
assert monthly.count() == 60
```

**Check it worked:** you should see **1825 daily rows** and **154 price spike half-hours**.

**1d. Understand grain before you build.** A Gold table answers one kind of question. Its **grain** says what one row means.

| Table | One row per | Rows | Answers |
|---|---|---|---|
| `silver_nem` (Day 3) | region and half-hour | 525,600 | everything, at full detail |
| `gold_daily_nem` (Day 3) | region and day | 1,825 | daily average and highest price, peak demand |
| `price_spikes` (Day 3) | region and half-hour above $5,000 | 154 | when and where prices spiked |
| `gold_monthly_nem` (today) | region and month | 60 | how prices moved through the year |

**1e. Build the monthly table.** Run the next cell.

```python
# 2a Copy Silver into 200 small files, as many small loads would
import time

SMALL = grid + "silver_small_files"
(spark.table(grid + "silver_nem").repartition(200)
    .write.mode("overwrite").saveAsTable(SMALL))

# The same question asked before and after
QUERY = f"""
SELECT max(price) AS top FROM {SMALL}
WHERE region = 'VIC1' AND market_day = DATE'2025-06-12'
"""

def measure():
    # Count the files, then time the query
    files = spark.sql(f"DESCRIBE DETAIL {SMALL}").first().numFiles
    start = time.time()
    top = spark.sql(QUERY).first().top
    return files, round(time.time() - start, 2), top

before = measure()
print("before: files, seconds, answer =", before)
```

**Check it worked:** **60 monthly rows** (5 regions × 12 months).

**Why a monthly table? It's an aggregation.** `GROUP BY region, month` folds about 30 daily rows into one monthly row. Each column says how they're combined:

| Column | Combines the days by | Tells you |
|---|---|---|
| `avg_price` | average of the daily averages | the typical price that month |
| `max_price` | highest daily maximum | the worst half-hour that month |
| `peak_demand_mw` | highest daily peak | the busiest moment on the grid |
| `intervals_over_5000` | sum of the daily counts | how many half-hours spiked |

There are three reasons to build it once in Gold instead of in each chart:
- **It fits the question.** "How did prices move through the year?" is a monthly question. Daily data gives 365 points per region, and five noisy lines are hard to read. Monthly gives 12.
- **Compute once, read many times.** The dashboard reads 60 rows instead of scanning 525,600 each time someone opens it.
- **One definition.** Everyone who uses "monthly price" gets the same number.

**Why this matters in data science and visualisation.** The grain decides what you can see. Aggregation shows the trend but hides detail. In the dashboard data, Victoria's average for June 2025 is **$264.60/MWh**, while its highest half-hour that month was **$17,500**. An average alone would hide the spike. That's why the table keeps `max_price` and the spike count beside the average, and why the dashboard also shows a single day.

One more trap: averaging daily averages gives the true monthly average only when every day has the same number of readings. Ours do: 288 each, checked in step 5. A day with missing readings would quietly skew the month. Steps 1 and 5 depend on each other.

### 2. Apply liquid clustering or OPTIMIZE and compare a query before and after (1 hour)

**The problem: small files.** Delta stores a table as files. Every query has to open each file it might need, read its footer and schedule work for it. That overhead is the same for a tiny file as for a big one. Pipelines that load data every few minutes (Auto Loader, streaming, frequent jobs) leave thousands of small files, and queries slow down even though the data is small.

We make the problem on purpose: a copy of Silver written as 200 files.

**2a.** Run the next cell.

```python
# 2b Cluster by the columns we filter on, then compact the files
spark.sql(f"ALTER TABLE {SMALL} CLUSTER BY (region, market_day)")
spark.sql(f"OPTIMIZE {SMALL} FULL")
after = measure()
print("before: files, seconds, answer =", before)
print("after:  files, seconds, answer =", after)
assert after[2] == before[2] == 17500 and after[0] < before[0]
```

**Check it worked:** about **200 files**, and the answer **17500.0**.

**2b. The fix.** Run the next cell.

```python
# 5a Look for missing or incomplete days in Gold
missing = spark.sql(f"""
SELECT r.region, d.day
FROM (SELECT DISTINCT region FROM {grid}gold_daily_nem) r
CROSS JOIN (
  SELECT explode(sequence(DATE'2024-07-01', DATE'2025-06-30')) AS day
) d
LEFT ANTI JOIN {grid}gold_daily_nem g
  ON g.region = r.region AND g.market_day = d.day
""")
short = spark.table(grid + "gold_daily_nem").where("intervals <> 288")
print(missing.count(), "missing days")
print(short.count(), "incomplete days")
assert missing.count() == 0 and short.count() == 0
```

It does two things:
- `CLUSTER BY (region, market_day)` turns on **liquid clustering**. Delta keeps rows with the same region and day close together. Choose the columns your queries filter on most: our dashboard and checks filter by region and date.
- `OPTIMIZE ... FULL` rewrites the files now. It packs small files together and sorts the rows by the cluster columns.

**Check it worked:** the file count drops and the answer stays the same. We saw **200 files, 1.46 s** before and **1 file, 0.80 s** after.

![Before: 200 small files with regions mixed, so every file is opened. After: one file with rows grouped by region and day](img/day-04/02a-clustering-before-after.png)

**Why 200 files became 1.** `OPTIMIZE` packs small files into bigger ones until each reaches a target size, usually hundreds of megabytes. Our whole year is only a few megabytes, so it all fits in one file. Clustering didn't choose "1". The table is just small.

**What each part did here, and what it does at scale.**
- **Here:** most of the speed-up comes from opening 1 file instead of 200.
- **At scale:** suppose the table holds five years of 5-minute data, or readings from millions of smart meters. Then it fills hundreds of large files. Delta records the smallest and largest `region` and `market_day` in each file. Because clustering keeps each file to a narrow range, a query for Victoria on 12 June reads only the few files whose ranges include it, and skips the rest. This is called **file skipping**. It means less data read, faster dashboards and a smaller compute bill.
- **Why liquid clustering instead of the older partitioning:** you can change the cluster columns later without rebuilding the table by hand, and it doesn't create thousands of tiny folders when a column has many values.

![Before: 200 files, 1.46 seconds. After: 1 file, 0.8 seconds. Both answer 17500. Below it, 0 missing days and 0 incomplete days](img/day-04/02-optimise-and-missing-days.png)

Timings on serverless compute vary from run to run, so trust the file count more than the seconds.

### 3. Build a Databricks SQL dashboard with three charts (1.5 hours)

**Plan the story first.** A good dashboard goes from overview, to comparison, to detail:

| Chart | Question it answers | Why this chart type |
|---|---|---|
| 1. Average price by month and region | What happened over the year? | **Line**, because time runs left to right |
| 2. Half-hours above $5,000/MWh | Which region spiked most? | **Bar**, because it compares categories |
| 3. Victoria on 12 June 2025 | What does a spike look like? | **Line**, zoomed in to one day |

**3a. Create the dashboard.**

![The New menu: 1 Dashboard, 2 Job (used in step 4)](img/day-04/03a-new-dashboard.jpg)

In the left menu, click **New → Dashboard** (1). A blank dashboard opens with two tabs: **Data** and a page tab.

**3b. Add the data first, then the charts.** A **dataset** is one SQL query. Charts don't hold data: they draw a dataset. Check each dataset's numbers *before* you chart them. A wrong dataset makes every chart built on it wrong.

![The Data tab: 1 Data, 2 Add SQL dataset, 3 Run. The result table shows the monthly rows](img/day-04/03b-data-tab.jpg)

1. Click the **Data** tab (1).
2. Click **Add SQL dataset** (2).
3. Paste the first query below and click **Run** (3). The result table appears underneath.
4. Repeat for the other two queries.

```sql
-- Dataset 1: monthly prices (for chart 1)
SELECT region, month, avg_price, max_price, intervals_over_5000
FROM workspace.grid.gold_monthly_nem
```

```sql
-- Dataset 2: spikes by region (for chart 2)
SELECT region, count(*) AS spike_half_hours
FROM workspace.grid.price_spikes
GROUP BY region
```

```sql
-- Dataset 3: Victoria on 12 June 2025 (for chart 3)
SELECT interval_end, price, demand_mw
FROM workspace.grid.silver_nem
WHERE region = 'VIC1' AND market_day = DATE'2025-06-12'
```

**Check it worked:** dataset 1 shows 60 rows. Dataset 2 shows NSW1 45, QLD1 23, SA1 48, TAS1 13 and VIC1 25 (these match Day 3). Dataset 3 shows 48 rows, one per half-hour.

**3c. Add each chart.**

![The page tab with the bar chart selected: 1 the chart button in the bottom toolbar, 2 the settings panel with Visualization, X axis, Y axis and Color](img/day-04/03c-chart-settings.jpg)

1. Click the page tab (it starts as **Untitled page**).
2. Click the chart button in the bottom toolbar (1), then click an empty spot on the canvas. An empty chart appears.
3. With the chart selected, set it up in the right panel (2):

| Chart | Dataset | Visualization | X axis | Y axis | Color |
|---|---|---|---|---|---|
| 1 | Dataset 1 | Line | `month` | `avg_price` | `region` |
| 2 | Dataset 2 | Bar | `region` | `spike_half_hours` | `region` |
| 3 | Dataset 3 | Line | `interval_end` | `price` | — |

4. Tick **Title** under **Widget**, and give each chart a title that includes the unit, such as `Average price by month and region ($/MWh)`. A reader should never have to guess whether a number is dollars, megawatts or a count.

You can also describe a chart in the widget's **Ask Genie** box. If you do, check the chart against the dataset. Genie's chat summary can get numbers wrong. In our run it said the peak was near $12,000, but the chart and the data show $17,500.

**3d.** Click the title at the top and rename the dashboard `NEM prices, July 2024 to June 2025`.

**Check it worked:** three charts. Prices rise in winter 2025, South Australia and New South Wales spike most, and Victoria jumps from near $0 to $17,500 in the evening of 12 June.

![Monthly average price by region, and half-hours above $5,000 by region](img/day-04/03-dashboard-top.png)

![Victoria's price on 12 June 2025 jumps above $10,000 after 4 pm and reaches $17,500](img/day-04/03-dashboard-vic.png)

### 4. Schedule the pipeline as a Job (paused outside demo windows) (1 hour)

**4a. Import the check notebook.** Import `day04_check.py` (downloaded in step 1a) into your Home folder, the same way as step 1b. It fails if any day is missing or incomplete:

```python
# Run by the nem_daily Job after the pipeline. A failed check fails the run,
# and the failure alert sends an email.
grid = "workspace.grid."
gold = spark.table(grid + "gold_daily_nem")

# Every region has every day from July 2024 to June 2025
missing = spark.sql(f"""
SELECT r.region, d.day
FROM (SELECT DISTINCT region FROM {grid}gold_daily_nem) r
CROSS JOIN (
  SELECT explode(sequence(DATE'2024-07-01', DATE'2025-06-30')) AS day
) d
LEFT ANTI JOIN {grid}gold_daily_nem g
  ON g.region = r.region AND g.market_day = d.day
""")

# Every day has all 288 five-minute intervals
short = gold.where("intervals <> 288")
print(missing.count(), "missing days,", short.count(), "incomplete days")
assert missing.count() == 0, "Some days are missing"
assert short.count() == 0, "Some days are incomplete"
```

**4b. Create the Job.** Click **New → Job** (see the New menu picture in step 3a) and rename it `nem_daily`.
1. **Add another task type → ETL Pipeline.** Name it `refresh_pipeline` and choose `nem_quality`. Click **Save task**.
2. **Add task → Notebook.** Name it `check_missing_days`, choose `day04_check` and keep **Depends on** `refresh_pipeline`. Click **Create task**.

**4c. Add a paused schedule.** In **Job details**, under **Schedules & Triggers**, click **Add trigger**. Choose **Scheduled**, every **1 Day**, and switch **Status** to **Paused**. Click **Create**.

**Check it worked:** the panel says **Every day · Paused**.

### 5. Monitor the Job: send an alert when it fails, and check that no day of data is missing (1 hour)

**5a. Missing days.** The last cell of `day04_gold` and the `check_missing_days` task build every expected region and day, then look for ones Gold doesn't have. We expect **0 missing days** and **0 incomplete days** (see the screenshot in step 2).

**5b. Failure email.** In **Job details → Job notifications**, click **Add notifications**. Choose **Email address**, type the address you sign in with, keep only **Failure** ticked and click **Save**.

**5c. Run it once.** On the **Runs** tab, click **Run now**. Wait about a minute.

**Check it worked:** one run with a green tick, and both task bars green. Ours took **1 m 17 s**.

![The nem_daily Job: one manual run succeeded in 1 minute 17 seconds, both tasks green, schedule Every day Paused](img/day-04/04-job-run-paused.png)

Because the schedule is paused, nothing runs again until you click **Run now** or unpause it.

### 6. Fill proof link, built and learned (1 hour)

Use one branch and one pull request for the code and the notes. You type every Git command.

**6a.** Export both notebooks (**File → Export → Source file**). Copy them into your work repository:

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Start from an up-to-date main
git switch main
```

```bash
# Bring down the latest work
git pull --ff-only
```

```bash
# One branch for today
git switch -c day-04
```

Put `day04_gold.py` and `day04_check.py` in `notebooks/`, and your notes and redacted screenshots in `notes/day-04/`.

```bash
# Stage today's files only
git add notebooks/day04_gold.py notebooks/day04_check.py notes/day-04
```

```bash
# Check the list
git status --short
```

You should see only today's files, each starting with `A`.

```bash
# Save and publish
git commit -m "Day 4: Gold model, dashboard and scheduled job"
```

```bash
# Publish the branch
git push -u origin day-04
```

```bash
# Open one pull request
gh pr create --base main --fill
```

```bash
# Wait for the tests
gh pr checks --watch
```

```bash
# Merge the pull request (Merge is for pull requests)
gh pr merge --merge
```

**6b.** Close the Issue with your proof (Close is for Issues).

First, find the two values you need. Run these from your work repository, still on today's branch:

```bash
# List your Issues and note today's number (the first column)
gh issue list --state all
```

```bash
# Print the proof link
echo "https://github.com/$(gh repo view --json nameWithOwner -q .nameWithOwner)/commit/$(gh pr view --json mergeCommit -q .mergeCommit.oid)"
```

If `gh issue list` shows no Issue for today, create it first with `gh issue create`.

```bash
# Close today's Issue with the evidence
gh issue close NUMBER --comment 'Proof: <commit link>
Built: <your results>
Learned: <three to five sentences>'
```

Put your real number in place of `NUMBER` and your link in place of the text in `< >`. If you leave the word `NUMBER`, GitHub answers `invalid issue format: "NUMBER"` and nothing is closed.

**Check it worked:** the pull request shows **Merged**, the Issue shows **Closed**, and the proof link opens when you're signed out.

## Clean up and cost
- Leave the `nem_daily` schedule **Paused**. Free Edition costs $0, but a running schedule uses your daily allowance.
- `silver_small_files` was only for the speed test. Drop it when you're done:

```python
# Remove the speed-test copy
spark.sql("DROP TABLE IF EXISTS workspace.grid.silver_small_files")
```

## What I learned
*(Write this yourself: 3–5 sentences about grain, small files, and what the Job does when a check fails.)*

## Check your understanding
**Why does the Job need a separate check, when the pipeline already has quality rules?**

The quality rules look at each row that arrives. They can't see a day that never arrived. The missing-day check compares Gold with the full calendar, so a missing file becomes a failed run and an email, instead of a quiet gap in the dashboard.
