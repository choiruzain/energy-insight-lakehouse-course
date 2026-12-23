import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs/labs/solutions/day-08"


def python_only(path):
    """The notebook as plain Python: magic lines (pip installs) are comments."""
    return path.read_text()


def test_notebooks_are_valid_python():
    for name in ("day08_chunks.py", "day08_embed.py"):
        ast.parse(python_only(ROOT / name), filename=name)


def test_no_key_or_endpoint_written_in_the_notebooks():
    text = (ROOT / "day08_embed.py").read_text()
    assert "dbutils.secrets.get" in text
    import re
    assert not re.search(r"api_key\s*=\s*['\"]", text), "key written in the notebook"
    assert not re.search(r"['\"]https://[^'\"]+\.azure\.com", text), "endpoint written in the notebook"


def test_empty_input_stops_before_writing():
    for name, write in (("day08_chunks.py", ".saveAsTable(TABLE)"), ("day08_embed.py", "client.embeddings.create")):
        text = (ROOT / name).read_text()
        assert text.index("assert ") < text.index(write), name


def test_each_pip_install_is_alone_in_its_cell():
    for name in ("day08_chunks.py", "day08_embed.py"):
        for cell in (ROOT / name).read_text().split("# COMMAND ----------"):
            lines = [l for l in cell.strip().splitlines() if l.strip()]
            if any("%pip" in l for l in lines):
                assert all(l.startswith("# MAGIC") for l in lines), name
