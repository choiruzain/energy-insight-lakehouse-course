# Day 13 · Forecast tomorrow's peak, then tell the story

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 5 hours.

**Where this fits in the case.** A grid operator plans for tomorrow's peak demand. Too low a forecast, and it may have to buy expensive power at short notice. Too high, and it pays for capacity it doesn't use. You have a year of daily peaks in your Gold table. Today you ask: **can a model forecast tomorrow's peak better than the simplest possible guess?** Then you package the whole project, so someone who has never seen it understands it in three minutes.

All steps were checked on 24 December 2026 on Databricks Free Edition.

## Goal
Compare three forecasts of next-day peak demand in MLflow, honestly. Then finish your README and record a demo. By the end of the day you have **an MLflow comparison, a final README and a demo video link**.

## Skills this proves
- **Machine learning**: features built from past values only, a split by date, and a baseline to beat.
- **MLflow**: a run per method, with parameters, metrics and the model logged, so you can compare them side by side.
- **Technical communication**: a README and a short demo that explain what you built and why it matters.

## Builds on what you know
If you've fitted a trend line in Excel, you've done the core of this: use past numbers to guess the next one. The new parts are discipline: never let the model see the future, and always compare it with a simple guess.

## Before you start
- Days 1–12 done. If anything from Days 8–12 is unticked, finish it first.
- Cost today: **$0**.

## Steps

### 1. Read the forecasting helpers (30 min)

Copy `src/energy_insight/forecast.py` and `tests/test_forecast.py` from the course repository into your repository. The helpers use only plain Python, so the tests run on your laptop:

```bash
# Run the forecast tests locally
python -m pytest tests/test_forecast.py -q
```

**Check it worked:** all tests pass.

Each row of the table is one **forecast origin**: on `market_day`, you forecast the next day's peak. `add_features` gives each row:

| Feature | Meaning |
|---|---|
| `lag1` | Today's peak |
| `lag6` | The peak six days ago: the same weekday as tomorrow, last week |
| `lag7` | The peak seven days ago |
| `mean7` | The average of the last seven days, today included |
| `dow`, `month` | Tomorrow's weekday and month |
| `target` | Tomorrow's actual peak: what we try to forecast |

Every feature uses only today and earlier days. `add_features` also raises an error if a region has a missing or repeated day, because a gap would quietly shift every lag by a day.

**Why split by date?** `split` puts every origin up to 31 March 2025 in training, and April–June 2025 in the test. A random split would mix them, so the model would learn from 20 May while being tested on 19 May. That's using the future to forecast the past, and it makes a model look better than it will be in real use.

### 2. Run the comparison (30 min)

Copy `docs/labs/solutions/day-13/day13_forecast.py` into `notebooks/`, and upload it with `src/` the same way as Day 10. Open it in Databricks and click **Run all**. It scores three methods on the same 450 forecasts (5 regions × 90 days):

1. **`persistence`**: tomorrow's peak equals today's.
2. **`same_weekday_last_week`**: tomorrow's peak equals the same weekday last week.
3. **`model_gbr`**: a gradient-boosted tree model (`HistGradientBoostingRegressor` from scikit-learn) trained on the features above, plus the region.

The scores:
- **MAE (mean absolute error)** is the average miss in MW.
- **MAPE (mean absolute percentage error)** is the average miss as a percentage of the actual peak.

Lower is better for both.

**Check it worked:** all cells succeed, and the last cell prints the winner.

![The three methods, ranked by mean absolute error: model_gbr 219.8 MW, persistence 221.9 MW, same_weekday_last_week 282.3 MW](img/day-13/13-01-three-scores.jpg)

| Method | MAE (MW) | MAPE |
|---|---|---|
| `model_gbr` | 219.8 | 4.25% |
| `persistence` | 221.9 | 4.17% |
| `same_weekday_last_week` | 282.3 | 5.92% |

### 3. Compare the runs in MLflow (20 min)

Open **Experiments** → `day13_forecast`, then click the **chart** icon above the runs list. MLflow draws one bar chart per metric, with one bar per run.

![MLflow comparison: mean absolute error per region for the three runs](img/day-13/13-02-mlflow-compare.jpg)

The model has a lower MAE than persistence overall. Look per region, though:

| Region | Persistence MAE (MW) | Model MAE (MW) |
|---|---|---|
| NSW1 | 416 | 405 |
| QLD1 | 209 | 129 |
| SA1 | 94 | 104 |
| TAS1 | 60 | 56 |
| VIC1 | 331 | 406 |

### 4. Say what the result really is (20 min)

Write this down in your own words, because it's the most important part of the day:
- **The model barely beats the simple guess.** Its MAE is 2 MW lower, about 1%. Its MAPE is slightly *worse*. On these numbers, you could not tell a manager the model is better.
- **It depends on the region.** In Queensland the model cuts the error by about 40%. In Victoria it's about 20% worse. A single overall number hides both.
- **"Same weekday last week" loses clearly.** A week is a long gap: demand changes more over seven days than over one. One likely reason is the weather, which we haven't measured, so treat it as an idea to test, not a finding.
- **What would help next:** temperature as a feature, to test that idea; and a test period longer than three months, since April–June covers only autumn and the start of winter.

A model that can't beat a simple baseline is still a result: you've measured it, so you know. Most forecasting work fails at exactly this point, by never comparing with the baseline at all.

### 5. Final README (1 hour)

Your repository README is the first thing a reviewer opens. Rewrite it with these sections, each short:

1. **What this is:** one sentence, for example "A lakehouse on Databricks that turns a year of Australian electricity market data into Gold tables, a dashboard, an AI assistant that cites its sources, and a demand forecast."
2. **Architecture:** a diagram, or a list from source to result: AEMO files → Bronze → Silver → Gold → dashboard, assistant, forecast.
3. **What it found:** two or three findings with numbers, for example 12 June 2025 and the forecast result above.
4. **How to run it:** the setup commands, from clone to the first Gold table.
5. **Cost:** what's free (Databricks Free Edition) and what's not (Azure OpenAI and AI Search, Days 8–10; the Azure platform, planned only on Days 11–12), with your credit before and after.
6. **Tests:** how to run them, and how many there are.
7. **Limits:** what it doesn't do, said plainly, like the forecast result.

**Check it worked:** ask someone who hasn't seen the project to read only the README for two minutes, then tell you what it does. If they can't, shorten it.

### 6. Record a 3-minute demo (1 hour)

Use a screen recorder, such as QuickTime on a Mac or the Xbox Game Bar on Windows. Write a script first and keep to it:

| Time | Show | Say |
|---|---|---|
| 0:00–0:20 | The README | The problem: what drove the price spikes in the NEM, and can we forecast demand? |
| 0:20–0:50 | The Day 5 dashboard | One finding with a number: 12 June 2025 |
| 0:50–1:40 | The Day 10 assistant answering a question | It queries the data and searches the report, then cites both |
| 1:40–2:20 | The Day 13 MLflow chart | The honest forecast result |
| 2:20–2:50 | The Day 11–12 Terraform plan and job run | The platform as code, at $0 |
| 2:50–3:00 | The README | Where to find the code |

Before you record:
- close every other tab and notification;
- sign out of anything showing your email;
- check no key, subscription ID or workspace address is on screen.

Upload the video as **unlisted**, for example on YouTube, and put the link in your README.

### 7. Save to GitHub (10 min)

```bash
git add src/energy_insight/forecast.py tests/test_forecast.py notebooks/day13_forecast.py README.md
git status --short
git commit -m "Day 13: next-day peak forecast with MLflow, final README and demo link"
git push
```

### 8. Finish the day (10 min)
1. Check each screenshot shows **no** email, account ID, key or workspace address. Black it out if it does.
2. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
- Databricks Free Edition: **$0**. Serverless compute stops by itself when idle.
- The `day13_forecast` experiment and the `workspace.grid.forecast_eval` table can stay: they're free, and the demo uses them.

## What I learned
*(Write this yourself: 3–5 sentences. Would you put the model into production? Why, or why not?)*

## Check your understanding
**A classmate's model gets an MAE of 90 MW, far better than yours. They split the rows at random into 80% training and 20% test. What do you tell them?**

The random split lets the model see the future. A test day in May has training days on both sides of it, and since `lag1` of one row is the `target` of the row before, the answer for many test rows sits almost word for word in the training data. The 90 MW is a measure of memory, not forecasting. Split by date instead: train on everything up to a cut-off, test on everything after it, and compare with persistence on the same test days. If the model still wins, that result means something.
