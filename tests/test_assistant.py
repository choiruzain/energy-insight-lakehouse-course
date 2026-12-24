from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from energy_insight.assistant import (
    TOOLS, check_sql, citations, format_hits, format_rows, missing_sources,
    run_assistant, safe_error, unqueried_tables,
)


@pytest.mark.parametrize("query", [
    "SELECT * FROM workspace.grid.gold_daily_nem",
    "with prices as (select * from WORKSPACE.GRID.price_spikes) select * from prices",
])
def test_wrap(query):
    assert check_sql(f" {query}; ") == f"SELECT * FROM ({query}) LIMIT 50"


@pytest.mark.parametrize("query", [
    "", "SHOW TABLES", "SELECT 1; SELECT 2", "SELECT * FROM other",
    "SELECT * FROM workspace.grid.doc_chunks", "SELECT DROP", "SELECT DELETE",
    "INSERT INTO other VALUES (1)", "SELECT * FROM workspace.grid.price_spikes, other",
    "SELECT * FROM workspace.grid.price_spikes JOIN other ON true",
    "SELECT * FROM (SELECT 1) a, other",
    "SELECT * FROM (SELECT * FROM workspace.grid.price_spikes) x, workspace.grid.doc_chunks",
    "SELECT * FROM workspace.grid.price_spikes WHERE region IN "
    "(SELECT region FROM system.access.audit)",
])
def test_reject(query):
    with pytest.raises(ValueError):
        check_sql(query)


def test_sources():
    answer = "[p.25] [p.8, p.40] [p.25] [table: price_spikes]"
    assert citations(answer) == {"pages": [8, 25, 40], "tables": ["price_spikes"]}
    assert {t["function"]["name"] for t in TOOLS} == {"search_documents", "run_sql"}


def test_format():
    assert format_hits([]) == "No matching passages."
    assert format_hits([{"page": 8, "text": "x" * 1300}]) == "[p.8] " + "x" * 1200
    assert format_rows(["a"], []) == "No rows."
    assert format_rows(["a", "b"], [(1, 2)]) == "a | b\n1 | 2"
    assert len(format_rows(["a"], [(1,)] * 60).splitlines()) == 51


DONE = "Done [table: gold_daily_nem]"


QUERY = "SELECT 1 FROM workspace.grid.gold_daily_nem"


def fake_client(name, arguments=f'{{"query":"{QUERY}"}}', answers=(DONE,)):
    call = NS(id="one", function=NS(name=name, arguments=arguments))
    first = NS(content=None, tool_calls=[call])
    replies = [NS(choices=[NS(message=first)], usage=NS(total_tokens=7))]
    replies += [NS(choices=[NS(message=NS(content=text, tool_calls=None))],
                   usage=NS(total_tokens=3)) for text in answers]
    return NS(chat=NS(completions=NS(create=Mock(side_effect=replies))))


def test_answer():
    client = fake_client("run_sql")
    result = run_assistant(client, "model", "?", {"run_sql": lambda q: "1"})
    assert result == {"answer": DONE, "tokens": 10, "steps": [
        {"tool": "run_sql", "query": QUERY, "output": "1"}], "unresolved": ""}
    messages = client.chat.completions.create.call_args.kwargs["messages"]
    assert messages[-2]["tool_calls"][0]["id"] == "one"
    assert messages[-1] == {"role": "tool", "tool_call_id": "one", "content": "1"}


@pytest.mark.parametrize("name", ["unknown", "run_sql"])
def test_recover(name):
    # An unknown tool queries nothing, so the tagged answer is asked again.
    client = fake_client(name, answers=(DONE, DONE))
    tools = {"run_sql": Mock(side_effect=ValueError("bad query"))}
    assert run_assistant(client, "model", "?", tools)["answer"] == DONE
    messages = client.chat.completions.create.call_args.kwargs["messages"]
    tool_replies = [m["content"] for m in messages if m["role"] == "tool"]
    assert tool_replies[0].startswith("Error:")


def test_limit():
    with pytest.raises(RuntimeError):
        run_assistant(fake_client("run_sql"), "model", "?", {}, max_steps=1)


def test_missing_sources():
    sql = [{"tool": "run_sql", "query": QUERY, "output": "1"}]
    both = sql + [{"tool": "search_documents", "query": "wind", "output": "[p.8]"}]
    assert missing_sources("Price was $17,500 [table: gold_daily_nem].", sql) == ""
    assert "add [table: gold_daily_nem]" in missing_sources("Price was $17,500.", sql)
    asked = [{"tool": "run_sql", "query": "SELECT * FROM workspace.grid.price_spikes",
              "output": "1"}]
    assert "[table: price_spikes] right after" in missing_sources("$9,000", asked)
    assert "[p.N]" in missing_sources("High [table: price_spikes].", both)
    assert missing_sources("No idea.", []) == ""


def test_retry_once_for_sources():
    client = fake_client("run_sql", answers=("Done", DONE))
    result = run_assistant(client, "model", "?", {"run_sql": lambda q: "1"})
    assert result["answer"] == DONE and result["tokens"] == 13
    messages = client.chat.completions.create.call_args.kwargs["messages"]
    assert messages[-1]["role"] == "user"
    assert "add [table: gold_daily_nem]" in messages[-1]["content"]


def test_no_second_retry():
    client = fake_client("run_sql", answers=("Done", "Still none"))
    result = run_assistant(client, "model", "?", {"run_sql": lambda q: "1"})
    assert result["answer"] == "Still none"


def test_unqueried_tables():
    steps = [{"tool": "run_sql", "output": "1",
              "query": "SELECT * FROM workspace.grid.gold_daily_nem"}]
    good = "Peak $17,500 [table: gold_daily_nem]."
    bad = "1,625 MW offline [table: price_spikes]."
    assert unqueried_tables(good, steps) == []
    assert unqueried_tables(bad, steps) == ["price_spikes"]
    assert "you did not query it" in missing_sources(good + " " + bad, steps)


def test_failed_query_is_not_evidence():
    steps = [{"tool": "run_sql", "output": "Error: ValueError: bad",
              "query": "SELECT * FROM workspace.grid.gold_daily_nem"}]
    assert unqueried_tables("$17,500 [table: gold_daily_nem]", steps) == [
        "gold_daily_nem"]


def test_safe_error_hides_addresses():
    text = safe_error(RuntimeError("401 for https://my-service.example.net/x?k=1"))
    assert "example.net" not in text and text.startswith("RuntimeError:")


def test_last_turn_keeps_the_draft():
    # The answer arrives on the last allowed turn: return it, flagged.
    client = fake_client("run_sql", answers=("Done",))
    result = run_assistant(client, "model", "?", {"run_sql": lambda q: "1"},
                           max_steps=2)
    assert result["answer"] == "Done" and "add [table:" in result["unresolved"]


def test_query_must_be_text():
    client = fake_client("run_sql", arguments='{"query": 5}', answers=(DONE, DONE))
    result = run_assistant(client, "model", "?", {"run_sql": lambda q: "1"})
    assert result["steps"][0]["output"].startswith("Error: ValueError")
