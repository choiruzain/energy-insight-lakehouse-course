"""Command line: python -m sprint_kit curriculum | lab N | site --progress P --site DIR"""
import argparse
from pathlib import Path

from .days import load_days, render_curriculum

ROOT = Path(__file__).resolve().parents[2]
DAYS = ROOT / "sprint" / "days.json"


def main() -> None:
    ap = argparse.ArgumentParser(prog="sprint_kit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("curriculum")
    lab = sub.add_parser("lab")
    lab.add_argument("day", type=int)
    site = sub.add_parser("site")
    site.add_argument("--progress", default=str(ROOT / "sprint" / "progress.json"))
    site.add_argument("--site", default=str(ROOT.parent / "personal-site" / "public"))
    args = ap.parse_args()
    if args.cmd == "curriculum":
        out = ROOT / "docs" / "labs" / "curriculum.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_curriculum(load_days(DAYS)))
        print(out)
    elif args.cmd == "lab":
        from .labs import check_sections, render_html, render_pdf
        md = ROOT / "docs" / "labs" / f"day-{args.day:02d}.md"
        missing = check_sections(md.read_text())
        if missing:
            raise SystemExit(f"{md.name} is missing sections: {', '.join(missing)}")
        build = ROOT / "docs" / "labs" / "build"
        html = render_html(md, build / f"day-{args.day:02d}.html")
        print(render_pdf(html, ROOT / "docs" / "labs" / "pdf" / f"day-{args.day:02d}.pdf"))

    elif args.cmd == "site":
        from .days import load_progress
        from .site import publish
        for path in publish(load_days(DAYS), load_progress(args.progress), ROOT / "docs" / "labs", args.site):
            print(path)


if __name__ == "__main__":
    main()
