# Changelog

What changed in the course, and why. Many fixes come from reading the sheets as a learner would and following every step on a fresh setup.

## 23 December 2026

**Changed**
- One repository for everything: the sheets are the walkthrough and the solution. A new `starter/` folder has each day's notebook with the answers taken out, for learners who want to write the code themselves.
- The sheets no longer ask learners to open Issues, branches or pull requests. Each day saves its code with `git add`, `git commit` and `git push` to `main`, and ends with a **Finish the day** check and a short reflection. Day 6 still deploys with GitHub Actions on every push to `main`.
- The Git guide covers commit and push only.
- The repository now holds only what learners use. The author's own planning tools (the progress tracker and the sheet and site builders) live elsewhere; the curriculum and PDFs are still here, ready to read.

**Added**
- The analysis *Why did Victoria's price hit $17,500?*, with its queries and charts, in `analysis/`.

## 22 December 2026

**Added**
- Day 7: Buffer and public polish. Update the README and draw an as-built architecture diagram, with planned parts dashed.
- Day 6: Asset Bundle and CI/CD. The pipeline and Job as code, deployed by GitHub Actions after the tests pass.
- Day 5: Governance in Unity Catalog. Comments, tags, a reader group with Gold-only access, and lineage.
- Days 0–4 finished, with screenshots, and solution files from Day 2 on.
- A "Start the course here" section on the front page, a question template, licences and this changelog.
- Day 2 now names the streaming skill: a box explains that Auto Loader is Spark Structured Streaming, compares the `availableNow` and time-based triggers, and says why this course runs the stream on a schedule.
- The curriculum and the Day 10 and Day 14 outlines now list course tasks only, and the plan files (`sprint/`, the curriculum generator) were brought up to date: the author's own publicity tasks were removed, and Day 14 now publishes a project page with GitHub Pages.

**Fixed after learner walk-through**
- Days 3–6 used a folder path that didn't match the one set up on Day 1. All sheets now use `~/Documents/energy-insight-lakehouse-work`.
- Windows learners were never told to install the GitHub CLI (`gh`), which later days need. Day 1 now installs it on Windows and Mac.
- Day 1 and Days 4–6 didn't explain how to create the day's Issue. Day 1 now has a step for it, and Days 4–7 give the exact command.
- Mac-only commands in Days 1 to 3 (`ls -t`, `grep`, `cp -n`, `{a,b}` file lists) now have PowerShell equivalents or forms that work on both.
- Day 1 expected an empty `notebooks/` folder, but the template already has a starter notebook. The sheet now explains what `git status` will show.
- Day 1 notes were written after the last push. A commit-and-push step now comes before closing the Issue.
- Mac's Terminal treated the `#` lines above commands as commands. Day 1 now shows the one-line fix.
- Pasting a placeholder such as `NUMBER` failed with `invalid issue format`. From Day 3 on, the sheets show how to look up the real value first.

**Fixed after technical review**
- Day 5's access check now looks for `SELECT` specifically, and the sheet explains that workspace access can come from other groups.
- Day 6 pins the Databricks CLI version in GitHub Actions, and binds the bundle to the existing pipeline and Job, so no copies are created.

## 17 December 2026
- Day 0 (free Linux server) and Day 1 (Databricks, Bronze, Silver and Gold) first published. Days 2–14 as outlines.
