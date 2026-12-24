import base64
import re

import pytest

from energy_insight.search import (
    batches, doc_key, index_definition, search_body, to_documents,
)


def test_key():
    chunk = "MWh ü/file.pdf#p4-c0"
    key = doc_key(chunk)
    assert re.fullmatch(r"[A-Za-z0-9_=-]+", key)
    assert base64.urlsafe_b64decode(key).decode() == chunk


def test_fields():
    index = index_definition()
    assert index["name"] == "aer-chunks"
    fields = {f["name"]: f for f in index["fields"]}
    assert set(fields) == {"id", "source", "chunk_id", "page", "text", "embedding"}
    assert fields["id"]["key"] and fields["source"]["filterable"]
    page = fields["page"]
    assert page["type"] == "Edm.Int32" and page["filterable"] and page["sortable"]
    assert fields["text"]["analyzer"] == "en.microsoft"
    vector = fields["embedding"]
    assert vector["dimensions"] == 1536
    assert vector["searchable"] and not vector["retrievable"]


def test_profile():
    index = index_definition("sample", 32)
    assert index["name"] == "sample"
    vector = next(f for f in index["fields"] if f["name"] == "embedding")
    assert vector["dimensions"] == 32
    profile, = index["vectorSearch"]["profiles"]
    algorithm, = index["vectorSearch"]["algorithms"]
    assert vector["vectorSearchProfile"] == profile["name"]
    assert profile["algorithm"] == algorithm["name"]
    assert algorithm["kind"] == "hnsw"
    assert algorithm["hnswParameters"]["metric"] == "cosine"


def test_document():
    row = dict(chunk_id="a#1", source="a", page=1, text="gas",
               embedding=[0.1] * 1536)
    assert to_documents([row]) == [
        {**row, "id": doc_key("a#1"), "@search.action": "mergeOrUpload"}
    ]


@pytest.mark.parametrize("rows", [[], [{"embedding": None}],
                                  [{"embedding": [0] * 1535}],
                                  [{"embedding": [0] * 1537}]])
def test_invalid_rows(rows):
    with pytest.raises(ValueError):
        to_documents(rows)


def test_batches():
    assert list(batches([1, 2, 3], 2)) == [[1, 2], [3]]
    assert [len(b) for b in batches(range(201))] == [100, 100, 1]


@pytest.mark.parametrize("mode", ["keyword", "vector", "hybrid"])
def test_query(mode):
    expected = {"select": "chunk_id,source,page,text", "top": 3}
    if mode != "vector":
        expected["search"] = "gas"
    if mode != "keyword":
        expected["vectorQueries"] = [
            {"kind": "vector", "fields": "embedding", "vector": [1], "k": 3}
        ]
    assert search_body(mode, "gas", [1]) == expected


@pytest.mark.parametrize("args", [
    ("other",), ("keyword", " "), ("vector",), ("hybrid", "gas"),
    ("hybrid", None, [1]),
])
def test_invalid_query(args):
    with pytest.raises(ValueError):
        search_body(*args)
