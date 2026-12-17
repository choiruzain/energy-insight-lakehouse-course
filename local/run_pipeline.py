"""Build the Bronze, Silver and Gold Delta tables on this computer, then check the result."""
from session import LAKE, RAW, start_spark

from energy_insight import transform as t

AER_COUNT = 15  # AER, "Electricity prices above $5,000/MWh, April to June 2025": "15 times in Victoria"


def save(df, name):
    df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(str(LAKE / name))
    return df.sparkSession.read.format("delta").load(str(LAKE / name))


if __name__ == "__main__":
    spark = start_spark()
    bronze = save(t.read_raw(spark, str(RAW / "PRICE_AND_DEMAND_*_VIC1.csv")), "bronze_price_demand")
    checked = t.check_rows(bronze)
    silver = save(t.silver(checked), "silver_price_demand")
    rejected = save(t.rejected(checked), "rejected_price_demand")
    gold = save(t.gold_daily(silver), "gold_daily")

    counts = {name: df.count() for name, df in [("bronze", bronze), ("silver", silver), ("rejected", rejected), ("gold", gold)]}
    print(counts)
    if counts["bronze"] != counts["silver"] + counts["rejected"]:
        raise SystemExit("FAILED: some rows were lost between Bronze and Silver")
    gold.orderBy("max_price", ascending=False).show(5)

    ours = t.high_price_half_hours(silver).where("region = 'VIC1' AND market_day BETWEEN '2025-04-01' AND '2025-06-30'").count()
    print(f"Half-hours above $5,000 in Victoria, Apr-Jun 2025: ours {ours}, AER {AER_COUNT}")
    if ours != AER_COUNT:
        raise SystemExit("FAILED: our count does not match the AER report")
    print("MATCH")
    spark.stop()
