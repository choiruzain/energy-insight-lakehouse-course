# Day 14 · Publish and tell the story

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 3 hours.

**Where this fits in the case.** For thirteen days you've built things. Today you make them easy to understand for someone with five minutes: a manager, a teammate, or anyone reviewing your work. You publish one web page that tells the whole story, from the question to the answer, with the evidence one click away.

## Goal
Publish a project page with GitHub Pages, with one short story per day. By the end of the day you have **a live project page**.

## Skills this proves
- **Stakeholder communication**: leading with findings, giving numbers with their source, and saying plainly what doesn't work.
- **Publishing from Git**: a page built from your repository, updated with every push.

## Builds on what you know
Your README (Days 7 and 13) is written for someone who will run the code. The project page is for someone who won't. It has fewer commands and more results.

## Before you start
- Day 13 done: your README is final and your screenshots are blacked out.
- Cost today: **$0**. GitHub Pages is free for public repositories.

## Steps

### 1. Create the page (45 min)

GitHub Pages can publish the `docs/` folder of your repository as a website. In your repository, create `docs/_config.yml`:

```yaml
title: Energy Insight Lakehouse
description: One sentence on what your project answers.
theme: jekyll-theme-minimal
```

Then create `docs/index.md` with these sections, in this order:

1. **The question,** in one bold sentence, then two sentences on what you built.
2. **Links** to your repository and your demo video (Day 13).
3. **One chart:** your best image, for example the 12 June 2025 price and demand.
4. **What it found:** three or four findings, each with a number and a link to the evidence.
5. **How it is built:** your architecture diagram, with a short list of what came after it.
6. **One story per day** (step 2).
7. **What it cost:** a small table, with your Azure credit before and after.
8. **Limits:** what it doesn't do, said plainly.
9. **Sources:** AEMO and the AER report.

Put the images the page uses into `docs/images/`, and link them with relative paths, such as `![Price and demand on 12 June 2025](images/spike-2025-06-12.png)`. Always write alt text: it describes the image for screen readers, and for anyone whose image doesn't load.

If your `.gitignore` ignores Markdown in `docs/`, add an exception, or the page is never committed:

```
!docs/index.md
```

**Check it worked:** `git status --short docs/` lists `docs/index.md` (with `??` before you add it). If it isn't listed, Git is still ignoring it.

### 2. Write one story per day (1 hour)

Each day gets three short lines:
- **Problem:** what wasn't possible before that day.
- **What I did:** the method, in plain words.
- **Result:** a number or a fact you can link to.

For example:

```markdown
**Day 2 · Load only what's new.**
- **Problem:** reloading a year of data every day is slow and wasteful.
- **What I did:** set up Auto Loader as a Structured Streaming query, with a checkpoint.
- **Result:** the first run loaded 60 files and 525,600 rows; the second run added 0.

[Notes](...) · [Code](...)
```

Some rules that make a story believable:
- **Every result has a number,** and every number can be checked behind a link.
- **Report what didn't work.** For example, "the forecast model barely beats the simple guess" builds more trust than a page where everything worked.
- **Say what was planned but not run.** For example: "the Azure platform is proven by `terraform plan`, not a live run".
- **No jargon without a reason.** If a reader needs to know what a term means, explain it in a few words.

**Check it worked:** for each day, click the evidence link and find the number your story gives. If you can't find it, change the story, not the link.

### 3. Check privacy, then publish (20 min)

```bash
# Should print nothing: no email, workspace address, account ID or GUID on the page
grep -nEi "@|dbc-|azuredatabricks|onmicrosoft|[0-9a-f]{8}-[0-9a-f]{4}-" docs/index.md docs/_config.yml
```

Open each image in `docs/images/` and check again that no email, ID, key or workspace address is visible.

```bash
git add docs/_config.yml docs/index.md docs/images
git commit -m "Day 14: project page"
git push
```

Turn on GitHub Pages. In your repository on GitHub, click **Settings** → **Pages**. Under **Build and deployment**, set **Source** to **Deploy from a branch**, the branch to `main` and the folder to `/docs`, then click **Save**. Or, with the GitHub CLI:

```bash
# Publish the docs folder of main as your project page
gh api repos/<your-user>/<your-repo>/pages -X POST -f "source[branch]=main" -f "source[path]=/docs"
```

**Check it worked:** after a minute or two, **Settings** → **Pages** shows *Your site is live at* `https://<your-user>.github.io/<your-repo>/`. Open it. Check every image loads and every link works.

### 4. Link it from everywhere (15 min)
1. Put the page link at the top of your README.
2. On GitHub, on your repository page, click the gear icon next to **About** and add the page as the **Website**.
3. Ask someone outside the course to read the page for five minutes, then tell you what the project found. If they can't, shorten the top of the page.

### 5. Finish the course (15 min)
1. Check one last time that each screenshot shows **no** email, account ID, key or workspace address.
2. Check Azure: `az group list -o table`. Delete any resource group you no longer need, after checking what's inside it. Your free credit ends 30 days after you signed up.
3. Write 3 to 5 sentences under **What I learned** below.

## Clean up and cost
- GitHub Pages: **$0**.
- Databricks Free Edition: **$0**.
- Azure: see step 5. Delete what you don't use before your credit ends.

## What I learned
*(Write this yourself: 3–5 sentences. Looking back at all 14 days, which day would you do differently, and how?)*

## Check your understanding
**Your page says "every answer cited its sources". A reviewer asks: "So it's always right?" What's the honest answer?**

No. The evaluation shows each answer that needed a source cited one, and that each cited table was really queried. It doesn't show that every page cited says what the answer claims: that still needs a person to check. And 10 questions is a small test. The honest claim is narrower: "it always shows where its answer came from, so you can check it". The page should say this under **Limits**, so the reviewer doesn't have to ask.
