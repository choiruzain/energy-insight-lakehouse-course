# Day 7 · Buffer and public polish

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours, plus time to catch up.

**Where this fits in the case** — You're halfway. Anyone who opens your repository sees the README first. Today it starts telling the truth: what's built, how it's checked, and how to run it, with a diagram of what actually exists.

All steps were checked on 22 December 2026.

## Goal
Finish anything left from Days 1–6, then update your README and architecture diagram so a visitor understands your project in two minutes. By the end of the day you have a **README on GitHub** that shows what you built.

## Skills this proves
- **Technical communication** — explaining a data platform to someone who has never seen it.
- **Honest documentation** — showing what is built and what is only planned, with evidence for each day.

## Builds on what you know
No new tool today. If you've written a project report or a handover note, a README is the same thing for a repository: the page a newcomer reads first.

## Before you start
- Days 1 to 6 done, or as far as you've got. Today is also catch-up time.
- Cost today: **$0**.

## Steps

### 1. Finish anything left from Days 1–6 (up to 3 hours)

**Why.** Later days build on these. A missing table on Day 3 becomes a broken Job on Day 6.

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Every day's code should be here
ls notebooks
```

```bash
# The newest run on main should say success
gh run list --branch main --limit 1
```

**Check it worked:** `notebooks` has `day01_lakehouse.py`, `day02_autoloader.py`, `nem_quality.py`, `day03_quality.py`, `day04_gold.py`, `day04_check.py` and `day05_governance.py`, and the latest run says `success`. If something is missing, go back to that day's sheet, step **Save … to GitHub**.

### 2. Update the architecture diagram to what is built (45 min)

**Why.** Your README still shows the course's *planned* design. A diagram of what actually runs is more useful and more honest: a reader can see at a glance which parts work today. Parts you haven't built yet stay on it, **dashed**, so nobody mistakes them for finished work.

**2a. Get the diagram.** Open `https://github.com/choiruzain/energy-insight-lakehouse-course` and click **docs** → **labs** → **solutions** → **day-07**. Download `architecture-built.html` and `architecture-built.png` (**Download raw file**) and put both in `docs/images/` in your work repository.

**2b. Open it.** Double-click `architecture-built.html`. It opens in your browser:

![The as-built diagram: AEMO files to the raw volume and bronze_nem, the nem_quality pipeline to Silver and Gold, the monthly table and the dashboard. Below: the Job, governance and GitHub Actions. Dashed: temperature, PDFs, the AI agent and Azure](img/day-07/03-diagram.png)

Check it against your own work:
- Every **solid** box should exist in your Databricks: the tables in **Catalog** → `workspace` → `grid`, the pipeline and the Job in **Jobs & Pipelines**, and the dashboard.
- Every **arrow** should match a step you ran: Auto Loader into `bronze_nem` (Day 2), the pipeline (Day 3), the monthly table (Day 4), the deploy (Day 6).
- The date in the subtitle should be the day you finished Day 6.

**2c. Change it if yours is different.** If something doesn't match, for example you skipped the dashboard, open `architecture-built.html` in a text editor (VS Code, or Notepad on Windows):
- To change the words in a box, find them with **Find** (Cmd + F or Ctrl + F) and type over them.
- To show a box as planned, find its title, for example `Dashboard`. Just before it, on the same line, is `class="b built"`: change `built` to `plan` for that box only.

Save the file and refresh the browser to see the change.

If you changed anything, replace the picture: take a screenshot of the diagram (**Mac:** Cmd + Shift + 4 and drag; **Windows:** Win + Shift + S) and save it over `docs/images/architecture-built.png`.

### 3. Update the README (45 min)

**Why.** The README is your project's front page. A visitor should learn four things fast: what it is, what works, how you know it works, and how to run it. Each claim should point to evidence: the code for each day, and a screenshot or two.

**3a. Start from the example.** In the same **solutions/day-07** folder, download `README-example.md`. Replace your README with it:

```bash
# Replace your README with the example (Mac)
mv ~/Downloads/README-example.md README.md
```

Windows (PowerShell):

```powershell
# Replace your README with the example
Move-Item ~/Downloads/README-example.md README.md -Force
```

**3b. Make it yours.** Open `README.md` in a text editor and change:
1. The last line, `Built by YOUR NAME.`: put your name.
2. **Status**: the date you finished Day 6.
3. Any number that differs from your own notes, such as row counts or run times. Every number on your front page should match something you can show.
4. The two screenshots under **What is built**, `docs/images/dashboard.png` and `docs/images/lineage.png`: save your own Day 4 dashboard and Day 5 lineage screenshots there with those names (black out your email first), or delete the line.

The top of the page shows the status in one paragraph (1):

![The README on GitHub: 1 the Status line](img/day-07/01-readme-top.jpg)

Further down, **What is built** has the diagram (1) and a table with one row per day (2). Ours links to notes; the example links to each day's code:

![What is built: 1 the as-built diagram, 2 one row per day with a link to the notes](img/day-07/02-what-is-built.jpg)

**Check it worked:**

```bash
# Should print nothing: no placeholder left
grep -n "YOUR NAME" README.md
```

Windows (PowerShell):

```powershell
# Should print nothing: no placeholder left
Select-String -Pattern "YOUR NAME" -Path README.md
```

### 4. Save and check the page (20 min)

```bash
# Stage the README, the diagram and the screenshots
git add README.md docs/images
```

```bash
# Check the list
git status --short
```

You should see `README.md` and files under `docs/images/` only.

```bash
# Save the change
git commit -m "Day 7: README and as-built architecture"
```

```bash
# Send it to GitHub
git push
```

The push also starts the Day 6 deploy. You only changed the README and pictures, so the deploy should be green with nothing new created: check it with `gh run list --branch main --limit 1`.

**Check it worked:** open your repository on GitHub. If it's public, use a private window, signed out, to see it as a visitor does; if it's private, look at it signed in. Read the page from top to bottom as a stranger would. Every link opens, and the diagram and screenshots show.

### 5. Finish the day (10 min)
1. Check your front page once more as a stranger: what it is, what works, how you know, how to run it.
2. Write 3 to 5 sentences under **What I learned** below.

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. Pull the repository on the VM and open `README.md` with `less README.md`: it should make sense even as plain text, without pictures.

## Clean up and cost
- Nothing to clean up. Today costs $0.

## What I learned
*(Write this yourself: 3–5 sentences about what a stranger should understand from your README, and what you changed to make that true.)*

## Check your understanding
**Why keep the planned parts on the diagram, dashed, instead of leaving them off?**

Leaving them off would hide where the project is going, and a reader would think it is finished. Drawing them solid would claim work you haven't done. Dashed boxes show both at once: what runs today, and what comes next. That honesty is what makes the rest of the page believable.
