# Energy Insight Lakehouse

Explains electricity price spikes in Victoria, Australia, using public market data and the regulator's reports.

**Status:** Days 1 to 6 of 14 done (22 December 2026). The pipeline runs in Databricks Free Edition: quality rules, Gold tables, a dashboard, a scheduled Job, governance, and automatic deployment from GitHub. The document assistant and Azure come next.

![Price and demand in Victoria on 12 June 2025](docs/images/spike-2025-06-12.png)

On 12 June 2025 the price reached $17,500 per MWh. Demand peaked higher the next day, but the price stayed at or below $1,006, so demand alone doesn't explain the spike. The regulator's report (see Sources) points to high demand, low wind and power station outages together.

## What is built

![What is built after Day 6: AEMO files flow through Bronze, the nem_quality pipeline, Silver and Gold to a dashboard. A Job runs it; GitHub Actions deploys it. Planned parts are dashed](docs/images/architecture-built.png)

| Day | Built | Proof |
|---|---|---|
| 1 | Bronze, Silver and Gold tables for Victoria, April to June 2025 | [notes](notes/day-01/notes.md) |
| 2 | Auto Loader: a full year for 5 regions, loading only new files | [notes](notes/day-02/notes.md) |
| 3 | Lakeflow pipeline `nem_quality` with 6 quality rules; 525,600 rows checked, 0 rejected; `price_spikes`, updated by a MERGE that is safe to re-run | [notes](notes/day-03/notes.md) |
| 4 | Monthly Gold table, a 3-chart dashboard, liquid clustering (200 files to 1), and the `nem_daily` Job with a missing-day check and failure email | [notes](notes/day-04/notes.md) |
| 5 | Comments and tags on every Silver and Gold table; a reader group that can read Gold only; lineage from raw file to dashboard | [notes](notes/day-05/notes.md) |
| 6 | The pipeline and Job as an Asset Bundle, deployed by GitHub Actions after the tests pass | [notes](notes/day-06/notes.md) |

![Monthly average price and half-hours above $5,000, by region](notes/day-04/dashboard.png)

![Lineage: raw files to Bronze, Silver, Gold and the dashboard](notes/day-05/lineage.png)

## How it is checked
- Every raw row ends up either in the clean table or in a rejected table with a reason. None may disappear.
- The local pipeline and the Day 1 Databricks tables count half-hours above $5,000 in Victoria for April to June 2025, and compare the result with the Australian Energy Regulator's report. Both give 15.
- In Databricks, 6 quality rules check every row. A row that fails one of the first five (missing region, date, demand or price, or a duplicate) goes to `rejected_nem` with its reason, so Bronze = Silver + rejected. The sixth only counts prices outside the market limits, below -$1,000 or above $17,500, so they can be looked at; it doesn't reject them.
- When the `nem_daily` Job runs, it refreshes the pipeline and then checks that every region in Gold has every day from July 2024 to June 2025, each complete. A failure fails the Job and sends an email.
- Tests cover broken dates, missing values, duplicates, negative prices and midnight. They run on every push, and deployment waits for them.

## Run it on Databricks
You need a Databricks workspace (Free Edition works), the Databricks CLI, and the AEMO files in `/Volumes/workspace/grid/raw/price_demand`, and `bronze_nem` loaded once by `notebooks/day02_autoloader.py`. The bundle doesn't do the load itself.

If you already built the pipeline and the Job by hand, bind them before the first deploy, or you get copies: see step 3 of the [Day 6 lab sheet](https://github.com/choiruzain/energy-insight-lakehouse-course/blob/main/docs/labs/day-06.md).

```bash
databricks auth login --host <your workspace address>
databricks bundle validate
databricks bundle deploy      # creates the pipeline and the Job
databricks bundle run nem_daily
```

The commands use your default CLI sign-in; add `--profile <name>` to use another. After that, every merge to `main` deploys automatically. GitHub needs two secrets: `DATABRICKS_HOST` and `DATABRICKS_TOKEN`.

## Run it on your laptop
You need Python 3.12 and Java 17 or newer (on a Mac: `brew install python@3.12 openjdk@21`).

```bash
make setup   # install the Python packages
make data    # download three months of AEMO data
make test    # run the tests
make run     # build the tables and check the result
make chart   # draw the chart above
```

## How it is organised
| Folder | Purpose |
|---|---|
| `notebooks/` | Databricks notebooks and the pipeline code, named by day |
| `resources/`, `databricks.yml` | The pipeline and the Job as an Asset Bundle |
| `notes/` | What I built each day, with screenshots |
| `src/energy_insight/` | Cleaning rules, written to run both locally and in Databricks |
| `local/` | Runs the rules on this computer |
| `scripts/` | Downloads the data |
| `tests/` | Tests for the cleaning rules |

The tables follow three layers: **Bronze** keeps the rows as published, **Silver** holds checked rows, and **Gold** has one row per region and day, per region and month, or per region and half-hour above $5,000.

The [original plan](docs/images/architecture.jpg) shows where the project is going.

## Sources
- Price and demand: Australian Energy Market Operator (AEMO). The data is not stored in this repo; `make data` downloads it.
- Australian Energy Regulator, *Electricity prices above $5,000/MWh, April to June 2025*, CC BY 4.0 AU.

Built by YOUR NAME.
