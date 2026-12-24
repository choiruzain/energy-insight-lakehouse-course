import ast
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "docs/labs/solutions/day-12"


def notebook(name):
    body = (ROOT / f"day12_{name}.py").read_text()
    assert body.startswith("# Databricks notebook source\n")
    ast.parse(body)
    return body


def test_landing():
    body = notebook("land")
    assert "https://www.aemo.com.au/aemo/data/nem/priceanddemand/" in body
    assert "PRICE_AND_DEMAND_{month}_{region}.csv" in body
    assert "Mozilla/5.0" in body
    assert "timeout=60" in body
    assert "st_size > 1024" in body


def test_daily_checks():
    body = notebook("build")
    assert re.search(r"-\s*interval 5 minutes", body, re.I)
    checks = [ast.unparse(n.test) for n in ast.walk(ast.parse(body))
              if isinstance(n, ast.Assert)]
    for number in ("17500", "288", "150", "5 * 30"):
        assert any(number in check for check in checks)
    assert "workspace.grid.gold_daily_nem" in body
