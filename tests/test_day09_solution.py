import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs/labs/solutions/day-09"
INDEX = (ROOT / "day09_index.py").read_text()
SEARCH = (ROOT / "day09_search.py").read_text()


def test_notebooks_parse():
    for text in (INDEX, SEARCH):
        assert text.startswith("# Databricks notebook source")
        ast.parse(text)


def test_credentials():
    for text in (INDEX, SEARCH):
        assert "https://" not in text
        assert not re.search(r"""(api_key\s*=|["']api-key["']:)\s*["']""", text)
        for key in ("endpoint", "key"):
            assert f'dbutils.secrets.get("azure-search", "{key}")' in text
            assert f'dbutils.secrets.get("azure-openai", "{key}")' in SEARCH


def test_guards():
    assert INDEX.index("assert rows") < INDEX.index("requests.put") < INDEX.index("requests.post")
    assert SEARCH.index("assert QUESTIONS") < SEARCH.index("client.embeddings.create") < SEARCH.index("requests.post")
    assert SEARCH.index("assert rows") < SEARCH.index(".saveAsTable")


def test_pip_cell():
    for text in (INDEX, SEARCH):
        for cell in text.split("# COMMAND ----------"):
            if "%pip" in cell:
                assert re.fullmatch(r"# MAGIC %pip install .+", cell.strip())
