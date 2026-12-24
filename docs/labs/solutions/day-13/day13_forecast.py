# Databricks notebook source
# Load the forecasting helpers from the project.
import importlib
import math
import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.append(os.path.abspath("../src"))
from energy_insight import forecast

importlib.reload(forecast)

# COMMAND ----------

# Collect just the three columns needed from 1,825 daily records.
gold = spark.table("workspace.grid.gold_daily_nem").select(
    "region", "market_day", "peak_demand_mw"
)
rows = [row.asDict() for row in gold.collect()]
train, test = forecast.split(forecast.add_features(rows))
assert train and test
# The last origin is 29 June. Its target is 30 June.
regions = sorted({r["region"] for r in test})
assert len(regions) == 5
indices = {
    region: [i for i, r in enumerate(test) if r["region"] == region]
    for region in regions
}
assert all(len(group) == 90 for group in indices.values())

# COMMAND ----------

# Learn the region columns from training data alone.
def design(records):
    frame = pd.DataFrame(records)[forecast.FEATURES + ["region"]]
    return pd.get_dummies(frame, columns=["region"], dtype=float)


X_train = design(train)
X_test = design(test).reindex(columns=X_train.columns, fill_value=0)
y_train = [float(r["target"]) for r in train]
actual = [float(r["target"]) for r in test]
persistence = list(map(float, forecast.predict_persistence(test)))
seasonal = list(map(float, forecast.predict_seasonal(test)))

# COMMAND ----------

# Score all three methods on the same rolling one-day forecasts.
user = spark.sql("SELECT current_user()").first()[0]
mlflow.set_experiment(f"/Users/{user}/lakehouse/day13_forecast")
scores = []


def score(name, predictions):
    metrics = {
        "mae_mw": forecast.mae(actual, predictions),
        "mape_pct": forecast.mape(actual, predictions),
    }
    assert math.isfinite(metrics["mae_mw"]) and metrics["mae_mw"] > 0
    scores.append({"model": name, **metrics})
    for region, group in indices.items():
        metrics[f"mae_{region}"] = forecast.mae(
            [actual[i] for i in group], [predictions[i] for i in group]
        )
    mlflow.log_params({"model": name, "train_end": forecast.TRAIN_END.isoformat()})
    mlflow.log_metrics(metrics)


with mlflow.start_run(run_name="persistence"):
    score("persistence", persistence)

with mlflow.start_run(run_name="same_weekday_last_week"):
    score("same_weekday_last_week", seasonal)

with mlflow.start_run(run_name="model_gbr"):
    model = HistGradientBoostingRegressor(random_state=42)
    model.fit(X_train, y_train)
    predicted = model.predict(X_test).tolist()
    mlflow.log_param("features", ",".join(X_train.columns))
    score("model_gbr", predicted)
    mlflow.sklearn.log_model(model, name="model", input_example=X_test.head(5))

# COMMAND ----------

# Keep market_day as the forecast origin. Actual is the following day's peak.
evaluation = [
    (r["region"], r["market_day"], actual[i], persistence[i],
     seasonal[i], predicted[i])
    for i, r in enumerate(test)
]
columns = ["region", "market_day", "actual", "persistence", "seasonal", "model"]
spark.createDataFrame(evaluation, columns).write.mode("overwrite").saveAsTable(
    "workspace.grid.forecast_eval"
)

# Compare the lowest mean absolute error with today's peak as the guess.
display(pd.DataFrame(scores).sort_values("mae_mw"))
winner = min(scores, key=lambda s: s["mae_mw"])
gain = scores[0]["mae_mw"] - winner["mae_mw"]
print(f"Winner: {winner['model']}. MAE reduction vs persistence: {gain:.2f} MW")
