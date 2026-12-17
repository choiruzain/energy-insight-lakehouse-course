# Day 1 · Sample solution

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

The author's own Day 1 notebook (`day01_lakehouse`), run on Databricks Free Edition on 17 December 2026: each cell's code and the output it gave. **Try the lab sheet first**, then compare. Your numbers should match exactly; timestamps and run times will differ.

## Step 3 · Test what the workspace can reach

This run used the address without `www.`; AEMO redirected it and it still worked. The sheet uses the `www.` address.

```python
import requests

targets = { "AEMO price files": "https://aemo.com.au/aemo/data/nem/priceanddemand/PRICE_AND_DEMAND_202506_VIC1.csv","Azure management": "https://management.azure.com", }

# Try each site for up to 15 seconds and print whether it answered

for name, url in targets.items():

    try:

        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        print(f"{name:20} reached, HTTP {r.status_code}") 
    
    except Exception as e:

        print(f"{name:20} BLOCKED: {type(e).__name__}")
```

**Output**

```text
AEMO price files     reached, HTTP 200
Azure management     reached, HTTP 400
```

## Step 4A · Download three months of AEMO data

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
    data = requests.get(BASE + name, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).content

    # Stop if AEMO sent something other than the expected CSV (an error page, say)
    assert data.startswith(b"REGION,SETTLEMENTDATE"), f"{name}: not the expected CSV"

    # Save it in the volume, exactly as downloaded
    with open(f"{VOLUME}/{name}", "wb") as f:
        f.write(data)
    print(name, len(data) // 1024, "KB")
```

**Output**

```text
PRICE_AND_DEMAND_202504_VIC1.csv 388 KB
PRICE_AND_DEMAND_202505_VIC1.csv 400 KB
PRICE_AND_DEMAND_202506_VIC1.csv 390 KB
```

## Check · Three files in the volume

```python
# in a new cell, lists three ﬁles of about 400 KB each.

display(dbutils.fs.ls("/Volumes/workspace/grid/raw/"))
# files = dbutils.fs.ls("/Volumes/workspace/grid/raw/")
# about_400kb = [f for f in files if 380*1024 <= f.size <= 420*1024][:3]
# display(about_400kb)
```

**Output**

| name | size | modificationTime |
|---|---|---|
| PRICE_AND_DEMAND_202504_VIC1.csv | 397820 | 1797422125000 |
| PRICE_AND_DEMAND_202505_VIC1.csv | 410287 | 1797422128000 |
| PRICE_AND_DEMAND_202506_VIC1.csv | 400176 | 1797422131000 |


## Check · The first rows of a raw file

```python
display(spark.read.csv("/Volumes/workspace/grid/raw/", header=True).limit(5))
```

**Output**

| REGION | SETTLEMENTDATE | TOTALDEMAND | RRP | PERIODTYPE |
|---|---|---|---|---|
| VIC1 | 2025/05/01 00:05:00 | 4917 | 77.30 | TRADE |
| VIC1 | 2025/05/01 00:10:00 | 4877.45 | 74.22 | TRADE |
| VIC1 | 2025/05/01 00:15:00 | 4862.77 | 71.79 | TRADE |
| VIC1 | 2025/05/01 00:20:00 | 4842.5 | 72.09 | TRADE |
| VIC1 | 2025/05/01 00:25:00 | 4800.86 | 71.88 | TRADE |


## Step 5 · Bronze

Expected: **26208** rows (91 days × 288 intervals).

```python
# Spark's column functions (F) and windows, used in this and later steps
from pyspark.sql import functions as F, Window

# All three monthly files in the volume: * matches 202504, 202505 and 202506
RAW = "/Volumes/workspace/grid/raw/PRICE_AND_DEMAND_*_VIC1.csv"

# The five columns in AEMO's files, in order
COLUMNS = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "PERIODTYPE"]

# Read every column as text (STRING), so no row can fail to load,
# and add the name of the file each row came from
bronze = (
    spark.read.csv(RAW, header=True,
                   schema=", ".join(f"{c} STRING" for c in COLUMNS))
    .select(*COLUMNS, F.col("_metadata.file_name").alias("source_file"))
)

# Save it as a Delta table registered in Unity Catalog, replacing any earlier copy
bronze.write.mode("overwrite").saveAsTable("workspace.grid.bronze_price_demand")

# Count the rows in the saved table
print(spark.table("workspace.grid.bronze_price_demand").count())
```

**Output**

```text
26208
```

## Step 6 · Silver and Rejected

```python
b = spark.table("workspace.grid.bronze_price_demand")

typed = b.select(
    F.col("REGION").alias("region"),
    # AEMO writes 2025/06/12 18:05:00. Market time has no time zone, so TIMESTAMP_NTZ keeps it as written.
    F.expr(r"""
        CASE WHEN SETTLEMENTDATE RLIKE '^[0-9]{4}/[0-9]{2}/[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$'
             THEN try_cast(replace(SETTLEMENTDATE, '/', '-') AS TIMESTAMP_NTZ)
        END
    """).alias("interval_end"),
    F.expr("try_cast(TOTALDEMAND AS DOUBLE)").alias("demand_mw"),
    F.expr("try_cast(RRP AS DOUBLE)").alias("price"),
    "source_file",
)

reason = (
    F.when(F.col("region").isNull(), "missing region")
    .when(F.col("interval_end").isNull(), "bad date")
    .when(F.col("demand_mw").isNull(), "missing demand")
    .when(F.col("price").isNull(), "missing price")
)
labelled = typed.withColumn("reject_reason", reason)

# The second copy of the same region and interval is a duplicate. Only good rows compete.
copy = F.row_number().over(
    Window.partitionBy("region", "interval_end", F.col("reject_reason").isNull())
    .orderBy("source_file", "demand_mw", "price")
)

checked = (
    labelled.withColumn("n", copy)
    .withColumn(
        "reject_reason",
        F.when(F.col("reject_reason").isNull() & (F.col("n") > 1), "duplicate")
        .otherwise(F.col("reject_reason")),
    )
    .drop("n")
)

# AEMO labels each interval by its END: the interval ending 00:00 belongs to the day before.
start = F.expr("interval_end - INTERVAL 5 MINUTES")
silver = (
    checked.where("reject_reason IS NULL")
    .drop("reject_reason")
    .withColumn("market_day", F.to_date(start))
    .withColumn("half_hour", F.hour(start) * 2 + F.floor(F.minute(start) / 30))
)

silver.write.mode("overwrite").saveAsTable("workspace.grid.silver_price_demand")
checked.where("reject_reason IS NOT NULL").write.mode("overwrite").saveAsTable("workspace.grid.rejected_price_demand")
```

**Output**

*(no output)*

## Check · No row lost

Bronze = Silver + Rejected. AEMO's April–June 2025 files are clean, so Rejected is 0.

```python
counts = {
    t: spark.table(f"workspace.grid.{t}").count()
    for t in ["bronze_price_demand", "silver_price_demand", "rejected_price_demand"]
}
print(counts)

assert counts["bronze_price_demand"] == counts["silver_price_demand"] + counts["rejected_price_demand"]
```

**Output**

```text
{'bronze_price_demand': 26208, 'silver_price_demand': 26208, 'rejected_price_demand': 0}
```

## Step 6 special case · Fake bad rows in memory

```python
# Build five test rows in memory only (nothing is saved to Unity Catalog)
cols = ["REGION", "SETTLEMENTDATE", "TOTALDEMAND", "RRP", "source_file"]

sample = spark.createDataFrame(
    [
        ("VIC1", "not a date", "5000", "100", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "abc", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", None, "100", "bad.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "100", "a.csv"),
        ("VIC1", "2025/06/12 18:05:00", "5000", "100", "b.csv"),
    ],
    cols,
)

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

**Output**

| region | interval_end | demand_mw | price | source_file | reject_reason |
|---|---|---|---|---|---|
| VIC1 | None | 5000.0 | 100.0 | bad.csv | bad date |
| VIC1 | 2025-06-12T18:05:00.000 | None | 100.0 | bad.csv | missing demand |
| VIC1 | 2025-06-12T18:05:00.000 | 5000.0 | None | bad.csv | missing price |
| VIC1 | 2025-06-12T18:05:00.000 | 5000.0 | 100.0 | b.csv | duplicate |


## Step 6 special case · Counts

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

**Output**

```text
{'bronze': 5, 'silver': 1, 'rejected': 4}
```

## Step 7 · Gold: one row per day

The five days with the highest price.

```sql
%sql
CREATE OR REPLACE TABLE workspace.grid.gold_daily AS
SELECT
    region,
    market_day,
    count(*)                AS intervals,
    round(avg(price), 2)    AS avg_price,
    max(price)              AS max_price,
    max(demand_mw)          AS peak_demand_mw,
    count_if(price > 5000)  AS intervals_over_5000
FROM workspace.grid.silver_price_demand
GROUP BY region, market_day;

SELECT *
FROM workspace.grid.gold_daily
ORDER BY max_price DESC
LIMIT 5;
```

**Output**

| region | market_day | intervals | avg_price | max_price | peak_demand_mw | intervals_over_5000 |
|---|---|---|---|---|---|---|
| VIC1 | 2025-06-12 | 288 | 1786.27 | 17500.0 | 7907.07 | 36 |
| VIC1 | 2025-06-26 | 288 | 2048.91 | 15974.34 | 8111.22 | 43 |
| VIC1 | 2025-06-11 | 288 | 603.9 | 10486.13 | 7816.03 | 6 |
| VIC1 | 2025-06-18 | 288 | 316.65 | 3758.92 | 8172.06 | 0 |
| VIC1 | 2025-06-27 | 288 | 315.31 | 3709.12 | 7652.6 | 0 |


## Step 8 · Check against the AER

The AER reported **15** half-hours above $5,000/MWh. Match.

```sql
%sql 
SELECT count(*) AS half_hours_over_5000 FROM (

SELECT market_day, half_hour, avg(price) AS avg_price

FROM workspace.grid.silver_price_demand

WHERE region = 'VIC1' AND market_day BETWEEN '2025-04-01' AND '2025-06-30'

GROUP BY market_day, half_hour ) WHERE avg_price > 5000;
```

**Output**

| half_hours_over_5000 |
|---|
| 15 |

