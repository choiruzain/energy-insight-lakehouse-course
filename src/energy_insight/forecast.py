"""Next-day peak demand forecasts. market_day is the forecast origin."""

from datetime import date, timedelta
from itertools import groupby
from statistics import mean

TRAIN_END = date(2025, 3, 31)
FEATURES = ["lag1", "lag6", "lag7", "mean7", "dow", "month"]
DAY = timedelta(days=1)


def add_features(rows):
    """Keep complete examples, with only tomorrow's label drawn from the future."""
    ordered = sorted(rows, key=lambda r: (r["region"], r["market_day"]))
    result = []
    for region, group in groupby(ordered, key=lambda r: r["region"]):
        days = list(group)
        for a, b in zip(days, days[1:]):
            if b["market_day"] != a["market_day"] + DAY:
                raise ValueError(f"Gap or duplicate in {region} at {b['market_day']}")
        peaks = [r["peak_demand_mw"] for r in days]
        # Need seven earlier days and one later day in this region.
        for i in range(7, len(days) - 1):
            tomorrow = days[i]["market_day"] + DAY
            if None in peaks[i - 7:i + 2]:
                continue
            example = dict(
                days[i], target=peaks[i + 1], lag1=peaks[i],
                lag6=peaks[i - 6], lag7=peaks[i - 7],
                mean7=mean(peaks[i - 6:i + 1]),
                dow=tomorrow.weekday(), month=tomorrow.month,
            )
            if None not in example.values():
                result.append(example)
    return result


def split(rows, train_end=TRAIN_END):
    # A random split would let later observations inform earlier forecasts.
    train, test = [], []
    for row in rows:
        (train if row["market_day"] <= train_end else test).append(row)
    return train, test


def predict_persistence(rows):
    return [r["lag1"] for r in rows]


def predict_seasonal(rows):
    """Tomorrow minus seven days is market_day minus six days."""
    return [r["lag6"] for r in rows]


def _pairs(actual, predicted):
    if not len(actual) or len(actual) != len(predicted):
        raise ValueError("Expected equal, non-empty series")
    return zip(actual, predicted)


def mae(actual, predicted):
    return mean(abs(a - p) for a, p in _pairs(actual, predicted))


def mape(actual, predicted):
    return 100 * mean(abs((a - p) / a) for a, p in _pairs(actual, predicted))
