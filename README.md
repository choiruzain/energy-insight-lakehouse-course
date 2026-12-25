# Energy Insight Lakehouse

[![Tests](https://github.com/choiruzain/energy-insight-lakehouse-course/actions/workflows/tests.yml/badge.svg)](https://github.com/choiruzain/energy-insight-lakehouse-course/actions/workflows/tests.yml)

A free 14-day course: build a data lakehouse in Databricks that explains why electricity in Victoria, Australia, hit $17,500 per MWh, using real public market data and the regulator's reports.

## What you'll build

![What learners build by Day 7: AEMO files flow through Bronze, a quality-checked pipeline, Silver and Gold tables to a dashboard. A scheduled Job runs it, and GitHub Actions deploys it. Planned parts are dashed](docs/labs/solutions/day-07/architecture-built.png)

By the end of Day 7 you have:
- Bronze, Silver and Gold tables for a year of 5-minute prices and demand across 5 regions, with quality rules and a table of rejected rows.
- A dashboard, a Job with a missing-day check and a failure alert (scheduled daily but paused, so it runs when you choose), and Gold-only access for a reader group.
- The pipeline written as code and deployed by GitHub Actions after the tests pass.
- Your own copy of this repository with the code for every day. GitHub Actions tests it on every push, and from Day 6 deploys it on every push to `main`.

**Time:** about 3 to 8 hours a day, plus 2 to 3 hours for the optional Day 0. **Cost:** $0 for Days 1 to 7, on free tiers. Days 8 to 10 use a few cents of Azure's free trial credit, and signing up needs a card. **You need:** a computer (Mac or Windows) and some Python or SQL. See [how the course is designed](docs/teaching-design.md).

## Start the course here
Each finished day has a lab sheet with every step, screenshots, and a check that it worked.

1. [Day 0](docs/labs/day-00.md) sets up a free Linux server, used as a backup and for the optional "On your own server" tasks. [Day 1](docs/labs/day-01.md) sets up Databricks, Git and GitHub, and starts the build.
2. Then follow the days in order: [2](docs/labs/day-02.md), [3](docs/labs/day-03.md), [4](docs/labs/day-04.md), [5](docs/labs/day-05.md), [6](docs/labs/day-06.md), [7](docs/labs/day-07.md).
3. Each sheet also comes as a PDF in [docs/labs/pdf](docs/labs/pdf). Notebooks and files to download are in [docs/labs/solutions](docs/labs/solutions), one folder per day.
4. Want to write the code yourself? The [starter](starter) folder has the notebooks for Days 1 to 5 with the answers taken out, and the sheet is there when you get stuck.
5. New to Git? The [Git guide](docs/labs/guide-git.md) shows how to save your work with commit and push.

**Status:** All 14 days, and the optional Day 0, have full lab sheets. Days 8 to 14 ([8](docs/labs/day-08.md), [9](docs/labs/day-09.md), [10](docs/labs/day-10.md), [11](docs/labs/day-11.md), [12](docs/labs/day-12.md), [13](docs/labs/day-13.md), [14](docs/labs/day-14.md)) add the AI assistant, Terraform, a forecast and a project page. The [curriculum](docs/labs/curriculum.md) lists all 14 days.

## The project

![Price and demand in Victoria on 12 June 2025](docs/images/spike-2025-06-12.png)

On 12 June 2025 the price reached $17,500 per MWh. Demand peaked higher the next day, but the price stayed at or below $1,006, so demand alone doesn't explain the spike. The regulator's report points to high demand, low wind and power station outages together.

**Analysis:** [Why did Victoria's price hit $17,500?](analysis/vic-price-spike.md) uses a year of the course's own Silver table. Spikes are 0.12% of the time but 20% of the spot cost, and on 12 June prices rose across the whole market at once while demand was high but ordinary, pointing to the supply side.

## How it is checked
- Every raw row ends up either in the clean table or in a rejected table with a reason. None may disappear.
- The pipeline counts half-hours above $5,000 in Victoria for April to June 2025 and compares the result with the Australian Energy Regulator's report. Both give 15.
- Tests cover broken dates, missing values, duplicates, negative prices and midnight. They run on every push.

## Run it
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
| `docs/labs/` | The lab sheets, PDFs, screenshots and solutions |
| `starter/` | The notebooks for Days 1 to 5 with the answers taken out |
| `notebooks/` | Your own notebooks, one per day |
| `analysis/` | The $17,500 analysis, its queries and charts |
| `src/energy_insight/` | Cleaning rules, written to run both locally and in Databricks |
| `local/` | Runs the rules on this computer |
| `scripts/` | Downloads the data |
| `tests/` | Tests for the cleaning rules |

The tables follow three layers: **Bronze** keeps the rows as published, **Silver** holds clean rows, and **Gold** has one row per day.

![Planned design](docs/images/architecture.jpg)

## Licence
The lab sheets and images are CC BY 4.0 ([details](LICENSE-docs.md)): you may reuse and adapt them with credit. The code is MIT ([LICENSE](LICENSE)). What changed and why: [changelog](CHANGELOG.md).

## Sources
- Price and demand: Australian Energy Market Operator (AEMO). The data is not stored in this repo; `make data` downloads it.
- Australian Energy Regulator, *Electricity prices above $5,000/MWh, April to June 2025*, CC BY 4.0 AU.

Built by Choiru Zain with Claude as an AI assistant.
