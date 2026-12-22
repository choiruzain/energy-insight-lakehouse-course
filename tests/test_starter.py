"""The starter notebooks must import into Databricks and still be valid Python."""
import ast
from pathlib import Path

STARTER = Path(__file__).resolve().parent.parent / "starter"


def test_starter_files_parse_and_have_todos():
    files = sorted(STARTER.glob("*.py"))
    assert len(files) == 7
    for f in files:
        text = f.read_text()
        ast.parse(text)
        assert "# TODO" in text, f.name
        if f.name != "nem_quality.py":  # a pipeline file, not a notebook
            assert text.startswith("# Databricks notebook source\n"), f.name
