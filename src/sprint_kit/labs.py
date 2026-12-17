"""Turn docs/labs/day-NN.md into a tutorial page (HTML) and a lab sheet (PDF)."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .scan import assert_clean

REQUIRED_SECTIONS = [
    "Goal",
    "Skills this proves",
    "Builds on what you know",
    "Before you start",
    "Steps",
    "Clean up and cost",
    "What I learned",
    "Check your understanding",
]
TEMPLATE = Path(__file__).parent / "templates" / "lab.html"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def check_sections(md: str) -> list[str]:
    found = {m.strip() for m in re.findall(r"^## (.+)$", md, flags=re.M)}
    return [s for s in REQUIRED_SECTIONS if s not in found]


def _title(md: str) -> str:
    m = re.search(r"^# (.+)$", md, flags=re.M)
    return m.group(1).strip() if m else "Lab sheet"


def render_html(md_path, out_html) -> Path:
    """Render one sheet; images under img/day-NN/ are copied next to the output."""
    md_path, out_html = Path(md_path), Path(out_html)
    assert_clean(md_path)
    md = md_path.read_text()
    out_html.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["pandoc", str(md_path), "--from", "gfm", "--to", "html5", "--standalone",
         "--template", str(TEMPLATE), "--metadata", f"pagetitle={_title(md)}",
         "--output", str(out_html)],
        check=True,
    )
    img_src = md_path.parent / "img" / md_path.stem
    if img_src.is_dir():
        shutil.copytree(img_src, out_html.parent / "img" / md_path.stem, dirs_exist_ok=True)
    return out_html


def render_pdf(html_path, out_pdf) -> Path:
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
             f"--user-data-dir={profile}", f"--print-to-pdf={out_pdf}",
             Path(html_path).resolve().as_uri()],
            check=True, capture_output=True,
        )
    return out_pdf
