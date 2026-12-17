import pytest

from energy_insight import transform as t

SCHEMA = t.RAW_SCHEMA + ", source_file STRING"


def row(date="2025/06/12 19:55:00", demand="7752.71", price="17500", region="VIC1", file="a.csv"):
    return (region, date, demand, price, "TRADE", file)


def check(spark, *rows):
    return t.check_rows(spark.createDataFrame(list(rows), SCHEMA))


@pytest.mark.parametrize("bad_row, reason", [
    (row(region=None), "missing region"),
    (row(date="not a date"), "bad date"),
    (row(date="2025/02/30 10:00:00"), "bad date"),
    (row(demand=None), "missing demand"),
    (row(price="abc"), "missing price"),
])
def test_broken_row_is_rejected_with_a_reason(spark, bad_row, reason):
    checked = check(spark, bad_row)
    assert t.silver(checked).count() == 0
    assert [r.reject_reason for r in t.rejected(checked).collect()] == [reason]


def test_good_row_is_kept(spark):
    assert t.silver(check(spark, row())).first().price == 17500


def test_negative_price_is_valid(spark):
    assert t.silver(check(spark, row(price="-50"))).count() == 1


def test_duplicate_keeps_one_row_and_loses_none(spark):
    checked = check(spark, row(price="1", file="a.csv"), row(price="2", file="b.csv"))
    assert [r.price for r in t.silver(checked).collect()] == [1]
    assert [r.reject_reason for r in t.rejected(checked).collect()] == ["duplicate"]


def test_broken_row_does_not_push_out_a_good_copy(spark):
    checked = check(spark, row(price=None, file="a.csv"), row(price="2", file="b.csv"))
    assert [r.price for r in t.silver(checked).collect()] == [2]


def test_same_time_in_two_regions_is_not_a_duplicate(spark):
    assert t.silver(check(spark, row(region="VIC1"), row(region="NSW1"))).count() == 2


def test_midnight_belongs_to_the_day_before(spark):
    r = t.silver(check(spark, row(date="2025/06/13 00:00:00"))).first()
    assert (str(r.market_day), r.half_hour) == ("2025-06-12", 47)


def test_half_hour_uses_the_average_price(spark):
    times = [f"2025/06/12 18:{m:02d}:00" for m in (5, 10, 15, 20, 25, 30)]
    one_spike = check(spark, *[row(date=d, price=p) for d, p in zip(times, ["17500"] + ["100"] * 5)])
    all_high = check(spark, *[row(date=d, price="6000") for d in times])
    assert t.high_price_half_hours(t.silver(one_spike)).count() == 0
    assert t.high_price_half_hours(t.silver(all_high)).count() == 1


def test_gold_has_one_row_per_region_and_day(spark):
    clean = t.silver(check(spark, row(), row(date="2025/06/12 20:00:00", price="100", demand="8000")))
    day = t.gold_daily(clean).first()
    assert (day.intervals, day.max_price, day.avg_price, day.peak_demand_mw, day.intervals_over_5000) == (2, 17500, 8800, 8000, 1)
