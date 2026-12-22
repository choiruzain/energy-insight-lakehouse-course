# Read the file beside this test, wherever pytest starts
import json
from pathlib import Path


def test_bronze_schema():
    # Load the schema captured from the table
    path = Path(__file__).with_name("bronze_schema.json")
    actual = json.loads(path.read_text())

    # Check names, order and types, including the two extra columns
    assert actual == [
        ["REGION", "string"],
        ["SETTLEMENTDATE", "string"],
        ["TOTALDEMAND", "string"],
        ["RRP", "string"],
        ["PERIODTYPE", "string"],
        ["source_file", "string"],
        ["loaded_at", "timestamp"],
    ]
