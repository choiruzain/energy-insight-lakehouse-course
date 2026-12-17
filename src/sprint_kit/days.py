"""The 14 sprint days (sprint/days.json) and Choiru's progress (sprint/progress.json)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass
class Day:
    n: int
    date: str
    title: str
    skills: list[str]
    bridge: str
    tasks: list[str]
    proof: str
    milestone: bool
    own_server: str = ""  # optional "On your own server" box: the same work on the Day 0 VM


@dataclass
class DayProgress:
    status: str
    tasks: list[bool]
    proof: str
    built: str
    learned: str
    done_on: str | None


def load_days(path) -> list[Day]:
    return [Day(**d) for d in json.loads(Path(path).read_text())]


def load_progress(path) -> dict[int, DayProgress]:
    path = Path(path)
    if not path.exists():
        return {}
    raw = json.loads(path.read_text()).get("days", {})
    out = {}
    for key, p in raw.items():
        out[int(key)] = DayProgress(
            status=p.get("status", "not_started"),
            tasks=[bool(t) for t in p.get("tasks", [])],
            proof=p.get("proof", "") or "",
            built=p.get("built", "") or "",
            learned=p.get("learned", "") or "",
            done_on=p.get("done_on"),
        )
    return out


def is_done(day: Day, p: DayProgress | None) -> bool:
    """Done = status done, every task ticked, proof is an https:// link. Missing ticks count as unticked."""
    if p is None or p.status != "done" or not p.proof.strip().startswith("https://"):
        return False
    return len(p.tasks) >= len(day.tasks) and all(p.tasks[: len(day.tasks)])


def short_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b}"


def render_curriculum(days: list[Day]) -> str:
    lines = [
        "# 14-day AI Data Engineer sprint: curriculum",
        "",
        "Generated from `sprint/days.json` by `python -m sprint_kit curriculum`. Do not edit by hand.",
        "",
    ]
    for d in days:
        star = " · LinkedIn milestone" if d.milestone else ""
        lines += [
            f"## Day {d.n} · {short_date(d.date)} · {d.title}{star}",
            "",
            f"**Skills:** {', '.join(d.skills)}  ",
            f"**Bridge:** {d.bridge}  ",
            f"**Proof:** {d.proof}",
            "",
        ]
        if d.own_server:
            lines += [f"**On your own server (optional):** {d.own_server}", ""]
        lines += [f"- [ ] {t}" for t in d.tasks]
        lines.append("")
    return "\n".join(lines)
