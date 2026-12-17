"""Build the /lakehouse build-log page from days.json and progress.json. Only done days appear."""
from __future__ import annotations

import html
import shutil
from datetime import date
from pathlib import Path
from string import Template

from .days import Day, DayProgress, is_done
from .labs import render_html
from .scan import UnsafeContent, find_secrets

TEMPLATE = Path(__file__).parent / "templates" / "lakehouse.html"
ARCHITECTURE = Path(__file__).resolve().parents[2] / "docs" / "images" / "architecture.jpg"


def _long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


def _done_days(days, progress):
    return [d for d in days if is_done(d, progress.get(d.n))]


def _card(day: Day, p: DayProgress, labs_dir: Path) -> str:
    e = html.escape
    star = '<span class="star">LinkedIn milestone</span>' if day.milestone else ""
    links = [f'<a href="{e(p.proof, quote=True)}">Proof</a>']
    if (Path(labs_dir) / f"day-{day.n:02d}.md").exists():
        links.append(f'<a href="day-{day.n:02d}.html">Tutorial</a>')
    return (
        f'<article class="day">\n<h3>Day {day.n} · {e(day.title)}{star}</h3>\n'
        f'<div class="when">{_long_date(p.done_on or day.date)} · {e(", ".join(day.skills))}</div>\n'
        f"<p><b>Built:</b> {e(p.built)}</p>\n<p><b>Learned:</b> {e(p.learned)}</p>\n"
        f'<p class="links">{" ".join(links)}</p>\n</article>'
    )


def build_page(days: list[Day], progress: dict[int, DayProgress], labs_dir) -> str:
    done = _done_days(days, progress)
    if done:
        skills = list(dict.fromkeys(s for d in done for s in d.skills))
        skills_html = '<ul class="skills">' + "".join(f"<li>{html.escape(s)}</li>" for s in skills) + "</ul>"
        cards = "\n".join(_card(d, progress[d.n], labs_dir) for d in reversed(done))
    else:
        skills_html = '<p class="empty">None yet.</p>'
        cards = f'<p class="empty">Day 1 starts {_long_date(days[0].date)}.</p>'
    return Template(TEMPLATE.read_text()).substitute(skills=skills_html, cards=cards)


def publish(days, progress, labs_dir, site_dir) -> list[Path]:
    """Write site_dir/lakehouse/: index.html, architecture.jpg and tutorials of done days."""
    page = build_page(days, progress, labs_dir)
    findings = find_secrets(page)
    if findings:
        raise UnsafeContent("lakehouse/index.html (from progress.json)", findings)
    out = Path(site_dir) / "lakehouse"
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for d in _done_days(days, progress):
        md = Path(labs_dir) / f"day-{d.n:02d}.md"
        if md.exists():
            written.append(render_html(md, out / f"day-{d.n:02d}.html"))
    if ARCHITECTURE.exists():
        shutil.copy(ARCHITECTURE, out / "architecture.jpg")
    index = out / "index.html"
    index.write_text(page)
    return [index, *written]
