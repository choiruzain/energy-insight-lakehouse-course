from pathlib import Path

from sprint_kit.days import DayProgress, is_done, load_days, render_curriculum

DAYS = Path(__file__).resolve().parents[1] / "sprint" / "days.json"


def progress(ticks, proof="https://github.com/x", status="done"):
    return DayProgress(status=status, tasks=ticks, proof=proof, built="b", learned="l", done_on="2026-12-16")


def test_fourteen_days_with_dates():
    days = load_days(DAYS)
    assert len(days) == 14
    assert days[0].date == "2026-12-16"
    assert days[13].date == "2026-12-29"


def test_milestones():
    assert [d.n for d in load_days(DAYS) if d.milestone] == [4, 7, 10, 14]


def test_is_done_requires_all_ticks_and_proof():
    day = load_days(DAYS)[0]
    n = len(day.tasks)
    assert not is_done(day, progress([True] * (n - 1) + [False]))
    assert not is_done(day, progress([True] * n, proof=""))
    assert not is_done(day, progress([True] * n, status="in_progress"))
    assert not is_done(day, None)
    assert is_done(day, progress([True] * n))


def test_tasks_length_mismatch():
    day = load_days(DAYS)[0]
    n = len(day.tasks)
    assert not is_done(day, progress([True] * (n - 1)))
    assert is_done(day, progress([True] * (n + 2)))


def test_load_progress_missing_file(tmp_path):
    from sprint_kit.days import load_progress
    assert load_progress(tmp_path / "nope.json") == {}


def test_curriculum_lists_every_day():
    days = load_days(DAYS)
    text = render_curriculum(days)
    assert "## Day 1 · 16 Dec" in text
    assert "## Day 14 · 29 Dec" in text
    for d in days:
        assert d.bridge in text


def test_is_done_requires_https_proof():
    day = load_days(DAYS)[0]
    n = len(day.tasks)
    assert not is_done(day, progress([True] * n, proof="javascript:alert(1)"))
    assert not is_done(day, progress([True] * n, proof="http://example.org"))


def test_own_server_box_on_days_1_2_4_6_12():
    days = {d.n: d for d in load_days(DAYS)}
    assert sorted(n for n, d in days.items() if d.own_server) == [1, 2, 4, 6, 12]
    text = render_curriculum(list(days.values()))
    assert text.count("**On your own server (optional):**") == 5
    assert days[1].own_server in text
