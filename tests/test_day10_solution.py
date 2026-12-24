import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs/labs/solutions/day-10"
TOOLS = (ROOT / "day10_tools.py").read_text()
DEMO = (ROOT / "day10_assistant.py").read_text()
EVAL = (ROOT / "day10_eval.py").read_text()


def test_notebooks_parse():
    for text in (TOOLS, DEMO, EVAL):
        assert text.startswith("# Databricks notebook source")
        ast.parse(text)


def test_credentials():
    for text in (TOOLS, DEMO, EVAL):
        assert "https://" not in text
        assert not re.search(r"""(api_key\s*=|["']api-key["']:)\s*["']""", text)
    for scope in ("azure-openai", "azure-search"):
        for key in ("endpoint", "key"):
            assert f'dbutils.secrets.get("{scope}", "{key}")' in TOOLS
    assert "dbutils.secrets" not in DEMO + EVAL


def test_setup():
    assert "%pip" not in TOOLS
    for text in (DEMO, EVAL):
        cells = [cell.strip() for cell in text.split("# COMMAND ----------")]
        pip = "# MAGIC %pip install openai==3.76.1"
        assert text.count("%pip") == 1
        assert cells.index(pip) < cells.index("# MAGIC %run ./day10_tools")


def test_guards():
    questions = next(node.value for node in ast.parse(EVAL).body
                     if isinstance(node, ast.Assign)
                     and ast.unparse(node.targets[0]) == "QUESTIONS")
    assert len(ast.literal_eval(questions)) == 10
    assert EVAL.index("assert QUESTIONS") < EVAL.index("for item in QUESTIONS")
    assert EVAL.index("assert rows") < EVAL.index("mlflow.start_run")
    assert EVAL.index("assert rows") < EVAL.index(".saveAsTable")
