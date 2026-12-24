import ast
from pathlib import Path


def test_forecast_notebook():
    path = Path(__file__).parents[1] / "docs/labs/solutions/day-13/day13_forecast.py"
    source = path.read_text()
    tree = ast.parse(source)
    assert source.startswith("# Databricks notebook source\n")
    assert "/Users/{user}/lakehouse/day13_forecast" in source
    for name in ("persistence", "same_weekday_last_week", "model_gbr"):
        assert f'mlflow.start_run(run_name="{name}")' in source
    assert "HistGradientBoostingRegressor(random_state=42)" in source
    fits = [ast.unparse(node) for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "fit"]
    assert fits == ["model.fit(X_train, y_train)"]
    assert '.write.mode("overwrite").saveAsTable(' in source
    assert "workspace.grid.forecast_eval" in source
    assert "%pip" not in source
    assert "https://" not in source
