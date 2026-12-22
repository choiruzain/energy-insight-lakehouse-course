# Starter: build it from scratch

The lab sheets in [docs/labs](../docs/labs) show every step with the full code. They are the walkthrough and the solution in one.

If you'd rather write the code yourself, start from these files instead. Each is a day's notebook with the answers taken out. The comments, the settings and the checks (`assert` lines) are kept, so you know what each part must do and can tell when it works. Every place you write code is marked `# TODO` (in SQL cells, `-- TODO`).

| File | Day | What you build |
|---|---|---|
| `day01_lakehouse.py` | 1 | Download three months of data; Bronze, Silver and Gold for Victoria |
| `day02_autoloader.py` | 2 | Load a year for five regions with Auto Loader; Delta history |
| `day03_quality.py` | 3 | Practice data, checks and the MERGE into `price_spikes` |
| `nem_quality.py` | 3 | The pipeline: checked, rejected, Silver and Gold tables |
| `day04_gold.py` | 4 | The monthly Gold table and the small-files speed test |
| `day04_check.py` | 4 | The missing-day check the Job runs |
| `day05_governance.py` | 5 | Comments, tags, access and lineage |

`nem_quality.py` is a pipeline file, not a notebook: Day 3, step 1 shows where it goes. Day 6 has no starter: its sheet builds the bundle files step by step. Day 7 writes your README.

## How to use a starter
1. Download the starter file (on GitHub: open it → **Download raw file**). In Databricks, import it as Day 4, step 1b shows: **Workspace** → **⋮** → **Import** → drop the file → **Import**. Open it and click **Connect** → **Serverless**.
2. Work through that day's sheet. Where the sheet shows code, write your own version in the matching TODO.
3. Run each cell. The `assert` lines stop with an error until your answer is right.
4. Stuck? The sheet has the full code for that step.

When you finish a day, export the notebook (**File** → **Export** → **Source file**) into the `notebooks/` folder of your copy of this repository, as the sheet's "Save" step shows.
