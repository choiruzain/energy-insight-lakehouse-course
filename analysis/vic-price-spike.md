# Why did Victoria's electricity price hit $17,500 per MWh?

An analysis of a year of 5-minute market data, July 2024 to June 2025, built from the Silver table of this project. 22 December 2026.

## Summary
- **Spikes are rare but expensive.** Victoria's price was above $5,000 per MWh in 124 of 105,120 five-minute intervals: 0.12% of the year, about 10 hours. Those 10 hours carry **20% of the year's wholesale spot cost**.
- **High demand came first, but it wasn't enough.** In this year's data, every one of the 124 intervals was in the top 10% of demand. Yet the year's highest-demand day, 16 December 2024 at 9,887 MW, peaked at only **$601**. Of the 28 days with demand above 8,000 MW, only 2 had a spike.
- **12 June 2025 wasn't even a high-demand day by the year's standard.** Demand peaked at 7,907 MW, and it never reached 8,000. The next day demand was higher, 8,409 MW, and the price stayed at or below $1,006.
- **It was a market-wide event, not a Victorian one.** From 17:15 to 20:00 on 12 June, all five regions traded mostly between about $9,000 and $17,500 together, apart from two brief dips at 18:25 and 18:35. Victoria alone had 36 intervals above $5,000 that evening, 29% of its whole year's count.
- **So the answer points to the supply side**, which this data doesn't contain. Prices moving together fit a shortage shared across the connected market. The Australian Energy Regulator's report for April to June 2025 names the causes: high demand, low wind and power station outages together.

## The question and the data
On 12 June 2025 Victoria's price reached the market price cap, $17,500 per MWh. The obvious explanation is "it was cold, so demand was high". This analysis tests that explanation with the data this project already has.

- **Table:** `workspace.grid.silver_nem`, built by the `nem_quality` pipeline (Day 3). 525,600 rows: 5 regions × 365 days × 288 five-minute intervals, each checked by six quality rules, 0 rejected.
- **Columns used:** region, interval end time, trading day, price ($/MWh) and total demand (MW).
- **Every number on this page** comes from a query in [`queries.sql`](queries.sql). Each can be run again in Databricks.

## Finding 1: ten hours carry a fifth of the cost

![Intervals above $5,000 are 0.118% of the year's 5-minute intervals but 20.1% of the wholesale spot cost](img/cost-share.png)

Spot cost here means price × energy, added up over the year: each 5-minute interval's price times its demand times 5 minutes (one twelfth of an hour). The shares above don't depend on that last factor. A handful of extreme intervals moves the annual total a lot. That's why the market has a price cap, and why retailers buy insurance (hedges) against exactly these hours.

It's the same in every region: intervals above $5,000 carry 8% (Tasmania) to 31% (South Australia) of each region's spot cost.

## Finding 2: demand raises the price, but doesn't make the spike

![Median price rises steadily with demand, from -$41 in the lowest demand group to $180 in the highest. All 124 intervals above $5,000 are in the highest group](img/demand-groups.png)

The 5-minute intervals are split into 10 equal groups by demand. The median price climbs steadily with demand, from **-$41** when demand is lowest (often sunny middays, when rooftop solar lowers demand on the grid and pushes prices below zero) to **$180** in the top group.

All 124 spikes sit in the top group. But that group has about 10,500 intervals, and only 1.2% of them spiked. So in this year, high demand came with every spike, but most high-demand intervals had no spike at all. The extremes of the year make the point:

| Day | Peak demand | Highest price |
|---|---|---|
| 16 Dec 2024, the highest-demand day | 9,887 MW | $601 |
| 3 Feb 2025 | 9,491 MW | $11,347 |
| 12 Jun 2025, the cap was hit | 7,907 MW | $17,500 |
| 13 Jun 2025, the next day | 8,409 MW | $1,006 |

Demand on 12 June was 1,980 MW below the year's peak. The spike needs another explanation.

## Finding 3: the whole market spiked at once

![Prices in all five regions on the evening of 12 June 2025. All rise above $9,000 at 17:15, reach $15,000 to $17,500 at about 19:30 and 20:00, and fall back after 20:00](img/12-june-regions.png)

On the evening of 12 June, the five regions moved together. They crossed $5,000 at 17:15 and sat around $10,000 for nearly three hours, apart from two brief dips at 18:25 and 18:35. At 19:25 and again at 19:55 all five passed $15,000, and Victoria hit the $17,500 cap. Tasmania dropped back first, at 20:05. The mainland followed, with a few brief spikes until about 21:30.

When connected regions' prices move together, it suggests the shortage was shared across the market, not confined to Victoria. A purely local problem would more likely show Victoria pulling away from its neighbours, and it didn't. This is an inference from prices alone: it can't rule out local causes that spread through the interconnectors.

The timing fits too. Over the whole year, 102 of Victoria's 124 spikes fall between 17:00 and 21:00, and 19 between 07:00 and 10:00; the other 3 sit just outside the evening window. These are the evening and morning peaks, when demand is high and solar output is low or zero.

## What the data can't tell us
- **The supply side.** This table has price and demand only: no wind or solar output, no outages, no interconnector flows, no bids. "There wasn't enough supply" is the inference; the reason for it comes from the regulator's report, which names low wind and power station outages.
- **Spot cost is not the bill.** Most energy is bought through contracts, so the 20% is the value at spot price, not what households paid.
- **One year.** Twelve months show the pattern; they can't show whether it is growing.
- **Price cap.** At $17,500 the price can't go higher, so the true scarcity on those intervals may have been greater.

## Conclusion
Victoria's price didn't hit $17,500 simply because demand was unusually high: the year's busiest day peaked at $601, and only 2 of the 28 days above 8,000 MW spiked. On 12 June, demand was high but ordinary, and prices rose across the whole connected market at the same time. That points to a shortage of supply, which the regulator's report attributes to low wind and power station outages. Demand set the stage; something on the supply side made the spike.

## Next steps
- Add the supply side: AEMO generation by fuel type, to test low wind directly (planned for later in the course).
- Ask the documents: the course's assistant (Days 8 to 10) will answer "why" questions from the regulator's report, with citations, next to the numbers.
- Forecast: Day 13 predicts the next day's peak demand. The finding here is a warning: forecasting demand well still won't predict spikes.

## Sources
- Australian Energy Market Operator (AEMO), aggregated price and demand data, 5-minute intervals, July 2024 to June 2025.
- Australian Energy Regulator, *Electricity prices above $5,000/MWh, April to June 2025*, CC BY 4.0 AU.
