"""The course is Choiru's own curriculum: it never names the university unit it borrowed ideas from."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNIT = re.compile(r"FIT\s?\d{4}|Monash|Nectar|Cinder", re.I)
PUBLIC = [ROOT / "sprint" / "days.json", ROOT / "sprint" / "tracker.template.html",
          *sorted((ROOT / "docs" / "labs").glob("*.md")),
          *sorted((ROOT / "src" / "sprint_kit").rglob("*.py")),
          *sorted((ROOT / "src" / "sprint_kit" / "templates").glob("*.html"))]


def test_no_unit_names_in_course_files():
    hits = [f"{p.relative_to(ROOT)}:{n}" for p in PUBLIC
            for n, line in enumerate(p.read_text().splitlines(), 1) if UNIT.search(line)]
    assert hits == []


def test_pages_credit_curriculum_and_claude_code():
    for name in ["lab.html", "lakehouse.html"]:
        text = (ROOT / "src" / "sprint_kit" / "templates" / name).read_text()
        assert "Curriculum by Choiru Za'in" in text and "Claude Code" in text, name
    assert "Claude Code" in (ROOT / "sprint" / "tracker.template.html").read_text()
