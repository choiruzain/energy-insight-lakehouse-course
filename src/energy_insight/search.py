"""Build Azure AI Search requests locally."""

import base64

INDEX = "aer-chunks"
API_VERSION = "2024-07-01"
DIMENSIONS = 1536


def doc_key(chunk_id):
    # File names and # can contain characters that keys cannot use.
    return base64.urlsafe_b64encode(chunk_id.encode()).decode()


def index_definition(name=INDEX, dimensions=DIMENSIONS):
    return {
        "name": name,
        "fields": [
            {"name": "id", "type": "Edm.String", "key": True},
            {"name": "chunk_id", "type": "Edm.String"},
            {"name": "source", "type": "Edm.String", "filterable": True},
            {"name": "page", "type": "Edm.Int32", "filterable": True,
             "sortable": True},
            {"name": "text", "type": "Edm.String", "searchable": True,
             "analyzer": "en.microsoft"},
            {"name": "embedding", "type": "Collection(Edm.Single)",
             "searchable": True, "retrievable": False,
             "dimensions": dimensions, "vectorSearchProfile": "chunks"},
        ],
        "vectorSearch": {
            "algorithms": [{"name": "nearest", "kind": "hnsw",
                            "hnswParameters": {"metric": "cosine"}}],
            "profiles": [{"name": "chunks", "algorithm": "nearest"}],
        },
    }


def to_documents(rows):
    documents = []
    for row in rows:
        if row.get("embedding") is None or len(row["embedding"]) != DIMENSIONS:
            raise ValueError("Each chunk needs a 1536-dimensional embedding")
        doc = {key: row[key] for key in
               ("chunk_id", "source", "page", "text", "embedding")}
        doc["id"] = doc_key(row["chunk_id"])
        doc["@search.action"] = "mergeOrUpload"
        documents.append(doc)
    if not documents:
        raise ValueError("No chunks to index")
    return documents


def batches(items, size=100):
    if size < 1:
        raise ValueError("Batch size must be positive")
    for start in range(0, len(items), size):
        yield items[start:start + size]


def search_body(mode, question=None, vector=None, k=3):
    if mode not in ("keyword", "vector", "hybrid"):
        raise ValueError("Unknown search mode")
    body = {"select": "chunk_id,source,page,text", "top": k}
    if mode in ("keyword", "hybrid"):
        if not question or not question.strip():
            raise ValueError("Supply a question")
        body["search"] = question
    if mode in ("vector", "hybrid"):
        if not vector:
            raise ValueError("Supply a question vector")
        body["vectorQueries"] = [
            {"kind": "vector", "fields": "embedding", "vector": vector, "k": k}
        ]
    return body
