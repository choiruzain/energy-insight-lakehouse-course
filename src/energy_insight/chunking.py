"""Split document text into chunks small enough to embed, keeping where each came from.

Plain Python, no Spark and no Azure: the same code runs in the tests and in Databricks.
"""
import re


def _paragraphs(text: str) -> list[str]:
    """Blank lines separate paragraphs; a PDF's line breaks inside a paragraph become spaces."""
    return [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip()]


def _split_long(paragraph: str, max_chars: int, overlap: int) -> list[str]:
    """Split one paragraph at spaces; the next chunk repeats up to `overlap` characters of words."""
    chunks, words = [], []

    def size(ws):
        return len(" ".join(ws))

    for word in paragraph.split():
        if len(word) > max_chars:  # a single "word" longer than the limit is cut
            if words:
                chunks.append(" ".join(words))
            pieces = [word[i:i + max_chars] for i in range(0, len(word), max_chars)]
            chunks.extend(pieces[:-1])
            words = [pieces[-1]]
            continue
        if words and size(words + [word]) > max_chars:
            chunks.append(" ".join(words))
            tail = []
            for w in reversed(words):
                if size([w] + tail) > overlap:
                    break
                tail.insert(0, w)
            words = tail if size(tail + [word]) <= max_chars else []
        words.append(word)
    if words:
        chunks.append(" ".join(words))
    return chunks


def chunk_text(text: str, max_chars: int = 1200, overlap: int = 150) -> list[str]:
    """Pack whole paragraphs into chunks of at most `max_chars`; split only paragraphs that don't fit."""
    if max_chars <= 0 or overlap < 0:
        raise ValueError("max_chars must be above 0 and overlap 0 or more")
    overlap = min(overlap, max_chars // 4)
    chunks, pack = [], ""
    for p in _paragraphs(text):
        if len(p) > max_chars:
            if pack:
                chunks.append(pack)
                pack = ""
            chunks.extend(_split_long(p, max_chars, overlap))
        elif not pack:
            pack = p
        elif len(pack) + 2 + len(p) <= max_chars:
            pack += "\n\n" + p
        else:
            chunks.append(pack)
            pack = p
    if pack:
        chunks.append(pack)
    return chunks


def chunk_pages(pages: list[str], source: str, max_chars: int = 1200, overlap: int = 150) -> list[dict]:
    """One row per chunk: source file, page number (from 1), chunk number on that page, and the text."""
    rows = []
    for page_no, page in enumerate(pages, start=1):
        for i, text in enumerate(chunk_text(page, max_chars, overlap)):
            rows.append({"chunk_id": f"{source}#p{page_no}-c{i}", "source": source,
                         "page": page_no, "chunk": i, "text": text})
    return rows
