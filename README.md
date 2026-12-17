# Energy Insight Lakehouse

Explains electricity price spikes in Victoria, Australia, using public market data and the regulator's reports.

**Status:** in progress. The local PySpark and Delta Lake pipeline works. Databricks, the document assistant and Azure come next.

![Price and demand in Victoria on 12 June 2025](docs/images/spike-2025-06-12.png)

On 12 June 2025 the price reached $17,500 per MWh. Demand peaked higher the next day, but the price stayed at or below $1,006, so demand alone doesn't explain the spike. The regulator's report points to high demand, low wind and power station outages together.

## How it is checked
- Every raw row ends up either in the clean table or in a rejected table with a reason. None may disappear.
- The pipeline counts half-hours above $5,000 in Victoria for April to June 2025 and compares the result with the Australian Energy Regulator's report. Both give 15.
- 13 tests cover broken dates, missing values, duplicates, negative prices and midnight. They run on every push.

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
| `src/energy_insight/` | Cleaning rules, written to run both locally and in Databricks |
| `local/` | Runs the rules on this computer |
| `scripts/` | Downloads the data |
| `tests/` | Tests for the cleaning rules |

The tables follow three layers: **Bronze** keeps the rows as published, **Silver** holds clean rows, and **Gold** has one row per day.

![Planned design](docs/images/architecture.jpg)

## Sources
- Price and demand: Australian Energy Market Operator (AEMO). The data is not stored in this repo; `make data` downloads it.
- Australian Energy Regulator, *Electricity prices above $5,000/MWh, April to June 2025*, CC BY 4.0 AU.

Built by Choiru Zain with Claude as an AI assistant.
