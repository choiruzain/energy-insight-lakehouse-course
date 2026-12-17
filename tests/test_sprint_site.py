import shutil
from pathlib import Path

from sprint_kit.days import DayProgress, load_days
from sprint_kit.site import build_page, publish

ROOT = Path(__file__).resolve().parents[1]
DAYS = load_days(ROOT / "sprint" / "days.json")
FIX = Path(__file__).parent / "fixtures"


def done(day_n, **kw):
    n = len(DAYS[day_n - 1].tasks)
    base = dict(status="done", tasks=[True] * n, proof="https://github.com/choiruzain/energy-insight-lakehouse",
                built="Built it", learned="Learned it", done_on=DAYS[day_n - 1].date)
    base.update(kw)
    return DayProgress(**base)


def labs_with(tmp_path, *days):
    labs = tmp_path / "labs"
    labs.mkdir()
    for n in days:
        text = (FIX / "day-99.md").read_text().replace("Day 99", f"Day {n}")
        (labs / f"day-{n:02d}.md").write_text(text)
    return labs


def test_only_done_days_shown(tmp_path):
    progress = {1: done(1), 2: done(2, proof=""), 3: done(3, status="in_progress")}
    html = build_page(DAYS, progress, tmp_path)
    assert "Day 1 ·" in html
    assert "Day 2 ·" not in html and "Day 3 ·" not in html


def test_skills_proven_from_done_days_only(tmp_path):
    html = build_page(DAYS, {1: done(1)}, tmp_path)
    for skill in DAYS[0].skills:
        assert f"<li>{skill}</li>" in html
    assert "<li>Auto Loader</li>" not in html


def test_card_uses_done_on_date(tmp_path):
    html = build_page(DAYS, {1: done(1, done_on="2026-12-17")}, tmp_path)
    assert "17 Dec 2026" in html
    assert "16 Dec 2026" not in html


def test_user_text_escaped(tmp_path):
    html = build_page(DAYS, {1: done(1, learned="<script>x</script> & y")}, tmp_path)
    assert "&lt;script&gt;" in html and "&amp; y" in html
    assert "<script>x" not in html


def test_no_tutorial_link_without_lab_sheet(tmp_path):
    html = build_page(DAYS, {1: done(1)}, tmp_path)
    assert "day-01.html" not in html


def test_tutorial_link_with_lab_sheet(tmp_path):
    html = build_page(DAYS, {1: done(1)}, labs_with(tmp_path, 1))
    assert 'href="day-01.html"' in html


def test_publish_writes_tutorial_only_for_done_days(tmp_path):
    labs = labs_with(tmp_path, 1, 2)
    shutil.copytree(FIX / "img", labs / "img")
    site = tmp_path / "site"
    publish(DAYS, {1: done(1)}, labs, site)
    assert (site / "lakehouse" / "index.html").exists()
    assert (site / "lakehouse" / "day-01.html").exists()
    assert not (site / "lakehouse" / "day-02.html").exists()


def test_empty_progress(tmp_path):
    html = build_page(DAYS, {}, tmp_path)
    assert "Day 1 starts 16 Dec 2026" in html
    assert 'class="day"' not in html


def test_milestone_flag_and_order(tmp_path):
    html = build_page(DAYS, {1: done(1), 4: done(4)}, tmp_path)
    assert html.index("Day 4 ·") < html.index("Day 1 ·")


def test_publish_refuses_secret_in_progress(tmp_path):
    import pytest
    from sprint_kit.scan import UnsafeContent
    with pytest.raises(UnsafeContent):
        publish(DAYS, {1: done(1, learned="mail me@example.com")}, tmp_path, tmp_path / "site")
    assert not (tmp_path / "site" / "lakehouse" / "index.html").exists()
