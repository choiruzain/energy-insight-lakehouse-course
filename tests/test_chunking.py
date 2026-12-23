import pytest

from energy_insight.chunking import chunk_pages, chunk_text


def test_short_text_is_one_chunk():
    assert chunk_text("Prices rose in Victoria.", max_chars=100) == ["Prices rose in Victoria."]


def test_empty_or_blank_text_gives_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []


def test_no_chunk_is_longer_than_the_limit():
    text = "\n\n".join(f"Paragraph {i}. " + "word " * 40 for i in range(20))
    chunks = chunk_text(text, max_chars=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)


def test_every_word_survives():
    words = [f"w{i}" for i in range(500)]
    chunks = chunk_text(" ".join(words), max_chars=200, overlap=0)
    assert " ".join(chunks).split() == words


def test_neighbouring_chunks_overlap():
    text = " ".join(f"w{i}" for i in range(300))
    a, b = chunk_text(text, max_chars=200, overlap=40)[:2]
    assert a.split()[-1] in b.split()[:15]


def test_a_paragraph_is_not_split_when_it_fits():
    p1 = "Demand was high but ordinary. " * 3
    p2 = "Supply fell across the market. " * 3
    chunks = chunk_text(p1.strip() + "\n\n" + p2.strip(), max_chars=120, overlap=0)
    assert chunks == [p1.strip(), p2.strip()]


def test_a_word_longer_than_the_limit_is_cut():
    chunks = chunk_text("x" * 250, max_chars=100, overlap=0)
    assert chunks == ["x" * 100, "x" * 100, "x" * 50]


def test_pages_keep_their_source_and_page_number():
    rows = chunk_pages(["First page text.", "", "Third page text."], source="aer-q2-2025.pdf")
    assert [(r["source"], r["page"], r["chunk"]) for r in rows] == [
        ("aer-q2-2025.pdf", 1, 0), ("aer-q2-2025.pdf", 3, 0)]
    assert rows[0]["chunk_id"] == "aer-q2-2025.pdf#p1-c0"
    assert rows[1]["text"] == "Third page text."


def test_pdf_line_breaks_inside_a_paragraph_become_spaces():
    rows = chunk_pages(["Prices rose\nacross the\nmarket.\n\nNew paragraph."], source="a.pdf", max_chars=20)
    assert [r["text"] for r in rows] == ["Prices rose across", "the market.", "New paragraph."]


def test_bad_limits_are_refused():
    with pytest.raises(ValueError):
        chunk_text("text", max_chars=0)
    with pytest.raises(ValueError):
        chunk_text("text", overlap=-1)
