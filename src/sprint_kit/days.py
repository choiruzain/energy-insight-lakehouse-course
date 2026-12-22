"""The 14 sprint days (sprint/days.json) and Choiru's progress (sprint/progress.json)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path


OUTCOMES = [  # what learners can do by the end, and the days that teach it
    ("Run Spark on your own cloud VM (IaaS) and in Databricks (PaaS), and explain the difference", "Days 0, 1"),
    ("Build a Databricks lakehouse that loads only new files with Spark Structured Streaming", "Days 1-3"),
    ("Check data quality, so no row disappears without a reason", "Days 1, 3"),
    ("Design tables for analysis, speed up a query and build a dashboard", "Day 4"),
    ("Schedule a pipeline, get an alert when it fails and spot missing data", "Day 4"),
    ("Control who can see data, and trace where it came from", "Day 5"),
    ("Test and deploy a pipeline automatically", "Day 6"),
    ("Prepare documents for AI, and search them by meaning", "Days 8, 9"),
    ("Build an AI assistant that uses tables and documents, and shows its sources", "Day 10"),
    ("Create and delete an Azure data platform with Terraform, and watch the cost", "Days 11, 12"),
    ("Train a small machine learning model, and compare it fairly with a simple guess", "Day 13"),
    ("Explain your work clearly to other people", "Days 7, 13, 14"),
]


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
        "## What you'll be able to do",
        "",
        "By the end of the course:",
        "",
        "| You can | Taught on |",
        "|---|---|",
        *[f"| {what} | {when} |" for what, when in OUTCOMES],
        "",
    ]
    for d in days:
        star = ""  # milestones are for the author's own tracker, not shown to students
        lines += [
            f"## Day {d.n} · {short_date(d.date)} · {d.title}{star}",
            "",
            f"**Skills:** {', '.join(d.skills)}  ",
            f"**Bridge:** {d.bridge}  ",
            f"**You'll have:** {d.proof}",
            "",
        ]
        if d.own_server:
            lines += [f"**On your own server (optional):** {d.own_server}", ""]
        lines += [f"- [ ] {t}" for t in d.tasks]
        lines.append("")
    return "\n".join(lines)
