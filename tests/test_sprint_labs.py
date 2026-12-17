import shutil
from pathlib import Path

import pytest

from sprint_kit.labs import CHROME, REQUIRED_SECTIONS, check_sections, render_html, render_pdf
from sprint_kit.scan import UnsafeContent

FIX = Path(__file__).parent / "fixtures"


def copy_fixture(tmp_path):
    src = tmp_path / "labs"
    shutil.copytree(FIX, src)
    return src / "day-99.md"


def test_missing_sections_reported():
    assert check_sections((FIX / "day-99.md").read_text()) == []
    assert check_sections("# Day\n\n## Goal\nx\n") == REQUIRED_SECTIONS[1:]


def test_render_html_has_title_and_image(tmp_path):
    md = copy_fixture(tmp_path)
    out = render_html(md, tmp_path / "site" / "day-99.html")
    html = out.read_text()
    assert "Day 99 · Test sheet" in html
    assert 'src="img/day-99/01-chart.png"' in html
    assert (tmp_path / "site" / "img" / "day-99" / "01-chart.png").exists()


def test_render_refuses_secrets(tmp_path):
    md = copy_fixture(tmp_path)
    md.write_text(md.read_text() + "\nWrite to me@example.com\n")
    with pytest.raises(UnsafeContent):
        render_html(md, tmp_path / "site" / "day-99.html")
    assert not (tmp_path / "site" / "day-99.html").exists()


@pytest.mark.skipif(not Path(CHROME).exists(), reason="Google Chrome not installed")
def test_render_pdf_creates_file(tmp_path):
    md = copy_fixture(tmp_path)
    html = render_html(md, tmp_path / "site" / "day-99.html")
    pdf = render_pdf(html, tmp_path / "day-99.pdf")
    assert pdf.read_bytes()[:4] == b"%PDF"
