from datetime import date, timedelta

import pytest

from energy_insight import forecast as f


def sample():
    return [
        dict(region=region, market_day=date(2025, 3, 24) + timedelta(days=i),
             peak_demand_mw=base + i)
        for region, base in [("A", 100), ("B", 200)]
        for i in range(20)
    ]


def test_features_and_baselines():
    rows = f.add_features(sample()[::-1])
    assert len(rows) == 24
    first = rows[0]
    assert first["market_day"] == date(2025, 3, 31)
    assert first["target"] == 108
    assert [first[k] for k in f.FEATURES] == [107, 101, 100, 104, 1, 4]
    assert rows[11]["target"] == 119
    assert rows[12]["target"] == 208
    assert f.predict_persistence(rows[::12]) == [107, 207]
    assert f.predict_seasonal(rows[::12]) == [101, 201]


def test_future_changes_label_only():
    raw = sample()
    before = f.add_features(raw)
    raw[10]["peak_demand_mw"] = 999
    after = f.add_features(raw)
    assert after[2]["target"] == 999
    for a, b in zip(before[:3], after[:3]):
        assert all(a[k] == b[k] for k in f.FEATURES)


def test_invalid_dates():
    raw = sample()
    with pytest.raises(ValueError):
        f.add_features(raw[:5] + raw[6:])
    with pytest.raises(ValueError):
        f.add_features(raw + raw[:1])


def test_split_by_origin():
    train, test = f.split(f.add_features(sample()))
    assert [r["market_day"] for r in train] == [date(2025, 3, 31)] * 2
    assert len(test) == 22
    assert min(r["market_day"] for r in test) == date(2025, 4, 1)


@pytest.mark.parametrize("metric, expected", [(f.mae, 25), (f.mape, 15)])
def test_errors(metric, expected):
    assert metric([100, 200], [110, 160]) == pytest.approx(expected)
    with pytest.raises(ValueError):
        metric([], [])
    with pytest.raises(ValueError):
        metric([1], [1, 2])
