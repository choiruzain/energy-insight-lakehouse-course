# Day 5 · Governance in Unity Catalog

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 8 hours.

**Where this fits in the case** — Other people will use your Gold tables. They need to know what each table means, where its numbers came from, and they should only see what they need.

All steps were checked in Databricks Free Edition on 22 December 2026.

## Goal
Describe and label your tables, give a reader group access to Gold only, and trace the monthly Gold table back to the raw AEMO files.

## Skills this proves
- **Data governance** — comments and tags that tell people what a table holds.
- **Data security** — least privilege: a reader group gets Gold and nothing else.
- **Data lineage** — a graph from the raw files to the dashboard.

## Builds on what you know
If you've used cloud identity and access (IAM roles, user pools): Unity Catalog grants decide who can read which table, the same way an IAM policy decides who can read which bucket.

## Before you start
- Day 4 finished: `gold_monthly_nem` exists and `nem_quality` has run.
- Create today's Issue, inside your work repository folder: `gh issue create --title "Day 5: Governance in Unity Catalog" --body "What I build today"`.
- Cost today: **$0**.

**Governance is three questions.** What is this data? (comments and tags) Who may use it? (grants) Where did it come from? (lineage) Today answers each one in order.

## Steps

### 0. Import today's notebook (10 min)

1. Open `https://github.com/choiruzain/energy-insight-lakehouse-course` and click **docs** → **labs** → **solutions** → **day-05** → `day05_governance.py` → **Download raw file**.
2. In Databricks, import it into your Home folder exactly as in Day 4, step 1b: **Workspace** → **⋮** → **Import** → drop the file → **Import**.
3. Open `day05_governance`, click **Connect** → **Serverless**.

Run one cell at a time with **Shift + Enter**. Don't click **Run all**: step 3 needs a group you create in the middle.

### 1. Add table and column comments to Silver and Gold (1 hour)

**Why.** A table name like `gold_daily_nem` means something to you today. In three months, or to a colleague, it won't. A comment is a sentence stored with the table. Everyone who opens it in the Catalog sees it, and AI tools such as Genie read it too, so better comments give better answers.

**1a. Describe each table.** Run cell 1.

```python
# 1a. Describe each Silver and Gold table in one sentence
T = "workspace.grid."
spark.sql(f"COMMENT ON TABLE {T}silver_nem IS 'Checked 5-minute NEM prices and demand from AEMO, 5 regions, July 2024 to June 2025'")
spark.sql(f"COMMENT ON TABLE {T}gold_daily_nem IS 'One row per region and day: average and highest price, peak demand'")
spark.sql(f"COMMENT ON TABLE {T}gold_monthly_nem IS 'One row per region and month, built from gold_daily_nem'")
spark.sql(f"COMMENT ON TABLE {T}price_spikes IS 'One row per region and half-hour with an average price above $5,000/MWh'")
print("Table comments added")
```

**1b. Describe the columns people ask about most.** Run cell 2.

```python
# 1b. Describe the columns people ask about most
# silver_nem and gold_daily_nem come from the pipeline, so they are materialized views
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN price COMMENT 'Regional reference price, $/MWh'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN demand_mw COMMENT 'Total demand in the region, MW'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}silver_nem ALTER COLUMN market_day COMMENT 'Trading day; 00:00 belongs to the day before'")
spark.sql(f"ALTER MATERIALIZED VIEW {T}gold_daily_nem ALTER COLUMN intervals COMMENT 'Readings that day; 288 means complete'")
# gold_monthly_nem is an ordinary table
spark.sql(f"ALTER TABLE {T}gold_monthly_nem ALTER COLUMN avg_price COMMENT 'Average of the daily average prices, $/MWh'")
print("Column comments added")
```

`silver_nem` and `gold_daily_nem` were created by the Day 3 pipeline, so they are **materialized views**. Use `ALTER MATERIALIZED VIEW` for their columns and `ALTER TABLE` for ordinary tables. We checked that the comments stay after the pipeline runs again.

**Check it worked:** run cell 3.

```python
# Check step 1: read the comments back
spark.sql("""
SELECT table_name, comment FROM workspace.information_schema.tables
WHERE table_schema = 'grid' AND table_name IN ('silver_nem', 'gold_daily_nem', 'gold_monthly_nem', 'price_spikes')
ORDER BY table_name
""").show(truncate=False)
```

You should see four tables, each with its sentence.

![The check cell lists gold_daily_nem, gold_monthly_nem, price_spikes and silver_nem, each with its comment](img/day-05/01-comments-check.jpg)

Now see it the way a colleague would. Click **Catalog** → **workspace** → **grid** → `silver_nem`.

![silver_nem in Catalog Explorer: 1 the table description, 2 the column comments, 3 the pii tag on region](img/day-05/01b-catalog-comments.jpg)

### 2. Tag columns, for example `source=AEMO` and `pii=false` (1 hour)

**Why.** A comment is for people to read. A **tag** is a label a computer can filter on. With tags you can ask "show me every table from AEMO" or "which columns hold personal information?" across hundreds of tables. `pii` means *personally identifiable information*, such as names, emails and addresses. Our region codes aren't personal, so we record `pii = false`. Saying so explicitly is part of the job. A missing tag tells nobody anything.

**2a–2b.** Run cell 4.

```python
# 2a. Tag each table with where it came from and its layer
for table, layer in [("silver_nem", "silver"), ("gold_daily_nem", "gold"),
                     ("gold_monthly_nem", "gold"), ("price_spikes", "gold")]:
    spark.sql(f"ALTER TABLE {T}{table} SET TAGS ('source' = 'AEMO', 'layer' = '{layer}')")

# 2b. Tag the region column: it holds no personal information
for table in ["silver_nem", "gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    spark.sql(f"ALTER TABLE {T}{table} ALTER COLUMN region SET TAGS ('pii' = 'false')")
print("Tags added")
```

**Check it worked:** run cell 5.

```python
# Check step 2: list the tags
spark.sql("""
SELECT table_name, tag_name, tag_value FROM workspace.information_schema.table_tags
WHERE schema_name = 'grid' ORDER BY table_name, tag_name
""").show()
spark.sql("""
SELECT table_name, column_name, tag_name, tag_value FROM workspace.information_schema.column_tags
WHERE schema_name = 'grid' ORDER BY table_name
""").show()
```

You should see 8 table tags (`layer` and `source` on four tables) and 4 column tags (`pii = false` on `region`).

![Eight table tags and four column tags](img/day-05/02-tags-check.jpg)

### 3. Create a reader group and grant it SELECT on Gold only (1.5 hours)

**Why.** **Least privilege** means giving people only the access their job needs. A manager reading the dashboard needs Gold. They don't need Bronze, which holds raw files that might later contain something sensitive, or the rejected rows. Grant access to a **group**, not to each person: when someone joins or leaves, you change the group once, and every grant follows.

**3a. Create the group.** This is done in the settings, not in SQL.

![The account menu: 1 Settings](img/day-05/03a-settings-menu.jpg)

1. Click your initial at the top right, then **Settings** (1).

![Settings: 1 Identity and access, 2 Manage next to Groups](img/day-05/03b-identity-access.jpg)

2. Click **Identity and access** (1), then **Manage** next to **Groups** (2).

![The Groups page: 1 Add group](img/day-05/03c-groups.jpg)

3. Click **Add group** (1).

![Typing nem_readers: 1 the Group box, 2 Add new group to account and workspace](img/day-05/03d-group-name.jpg)

4. Type `nem_readers` in the **Group** box (1). It doesn't exist yet, so click **Add new group to account and workspace** (2). An *account* group is the kind Unity Catalog can grant to.

![Entitlements: 1 Workspace access switched Off, 2 Add group](img/day-05/03e-entitlements.jpg)

5. Switch **Workspace access** to **Off** (1), so this group doesn't add the right to create notebooks or jobs. Keep **Admin access** **Off**. Click **Add group** (2).

   Entitlements add up: a person gets everything any of their groups allows. Every user is also in the built-in `users` group, which has workspace access, so a real reader would still get it from there. The table grants in 3b are what actually keep readers to Gold.

![nem_readers appears with 0 members, source Account](img/day-05/03f-group-added.jpg)

**Check it worked:** `nem_readers` appears with **0** members. We keep it empty. No real person gains access, but the rules are in place for when someone joins.

**3b. Grant read access to Gold.** Back in the notebook, run cell 6.

```python
# 3b. Let the nem_readers group read Gold, and nothing else
G = "`nem_readers`"
spark.sql(f"GRANT USE CATALOG ON CATALOG workspace TO {G}")
spark.sql(f"GRANT USE SCHEMA ON SCHEMA workspace.grid TO {G}")
for table in ["gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    spark.sql(f"GRANT SELECT ON TABLE {T}{table} TO {G}")
print("Grants added")
```

Reading a table takes three grants, one per level: `USE CATALOG` lets you see into the catalog, `USE SCHEMA` lets you see into `grid`, and `SELECT` lets you read rows. Leave out any one of them and the reader sees nothing.

**Check it worked:** run cell 7.

```python
# Check step 3: which tables can nem_readers read?
for table in ["bronze_nem", "silver_nem", "rejected_nem", "gold_daily_nem", "gold_monthly_nem", "price_spikes"]:
    rows = spark.sql(f"SHOW GRANTS ON TABLE {T}{table}").where("Principal = 'nem_readers' AND ActionType = 'SELECT'").collect()
    print(f"{table:18} {'can read' if rows else 'no access'}")
```

The check looks for `SELECT` on each table, because that's the privilege that lets you read rows. `USE CATALOG` and `USE SCHEMA` only open the way to the tables.

![bronze_nem, silver_nem and rejected_nem: no access. The three Gold tables: can read](img/day-05/03g-grants-check.jpg)

You can see the same in the Catalog: open `gold_daily_nem` → **Permissions**.

![Permissions tab of gold_daily_nem: 1 the tab, 2 nem_readers has SELECT](img/day-05/03h-permissions.jpg)

### 4. Show the lineage graph from raw file to Gold table (1 hour)

**Why.** When a number on the dashboard looks wrong, the first question is "where did it come from?" Unity Catalog records lineage for you: every time a notebook or pipeline reads one table and writes another, it draws the link. You didn't write any lineage code. It came from running Days 1 to 4.

1. Click **Catalog** → **workspace** → **grid** → `gold_monthly_nem`.
2. Click the **Lineage** tab (1), then **See lineage graph** (2).

![The Lineage tab of gold_monthly_nem: 1 Lineage, 2 See lineage graph. It lists the dashboard downstream, and gold_daily_nem and day04_gold upstream](img/day-05/04a-lineage-tab.jpg)

3. The graph opens one step back. Click the small **+** on the left edge of the leftmost box to go one step further upstream. Repeat until you reach the `raw` volume.
4. Drag the canvas to see each part.

![Part 1: the raw volume feeds bronze_nem, which feeds checked_nem. Part 2: checked_nem feeds silver_nem, then gold_daily_nem, then gold_monthly_nem, then the dashboard](img/day-05/04b-lineage-graph.png)

**Check it worked:** you can follow one path: `raw` volume → `bronze_nem` → `checked_nem` → `silver_nem` → `gold_daily_nem` → `gold_monthly_nem` → dashboard. Tags show on each box, for example `layer: gold`.

**Read the graph like a detective.** Ours also shows `bronze_nem_practice` feeding `checked_nem`. That's the practice table from Day 3, still connected. Lineage shows forgotten clutter as well as the main path. The clean-up below drops the table. The graph will still show it for a while, because lineage keeps a year of history: it records what *happened*, not only what exists now.

### 5. Fill proof link, built and learned (1 hour)

**5a.** Export `day05_governance` (**File → Export → Source file**) into `notebooks/` in your work repository. Put your notes and redacted screenshots in `notes/day-05/`. Check every screenshot for your email address: the lineage boxes and the account menu both show it.

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Start from an up-to-date main
git switch main
```

```bash
# Bring down the latest work
git pull --ff-only
```

```bash
# One branch for today
git switch -c day-05
```

```bash
# Stage today's files only
git add notebooks/day05_governance.py notes/day-05
```

```bash
# Check the list: only today's files, each starting with A
git status --short
```

```bash
# Save the change
git commit -m "Day 5: governance in Unity Catalog"
```

```bash
# Publish the branch
git push -u origin day-05
```

```bash
# Open one pull request
gh pr create --base main --fill
```

```bash
# Wait for the tests
gh pr checks --watch
```

```bash
# Merge the pull request
gh pr merge --merge
```

**5b. Close the Issue.** First find the two values you need:

```bash
# List your Issues and note today's number (the first column)
gh issue list --state all
```

```bash
# Print the proof link
echo "https://github.com/$(gh repo view --json nameWithOwner -q .nameWithOwner)/commit/$(gh pr view --json mergeCommit -q .mergeCommit.oid)"
```

```bash
# Close today's Issue with the evidence
gh issue close NUMBER --comment 'Proof: <commit link>
Built: <your results>
Learned: <three to five sentences>'
```

Put your real number in place of `NUMBER` and your link in place of the text in `< >`. If you leave the word `NUMBER`, GitHub answers `invalid issue format: "NUMBER"` and nothing is closed.

**Check it worked:** the pull request shows **Merged**, the Issue shows **Closed**, and the proof link opens when you're signed out.

## Clean up and cost
- Free Edition costs $0.
- Remove the Day 3 practice table that lineage found, and the Day 4 speed-test copy. Add a new cell at the bottom of `day05_governance` (hover below the last cell and click **+ Code**), paste this and run it:

```python
# Remove leftovers you no longer need
spark.sql("DROP TABLE IF EXISTS workspace.grid.bronze_nem_practice")
spark.sql("DROP TABLE IF EXISTS workspace.grid.silver_small_files")
```

- Keep `nem_readers` and its grants. To undo them later, run `REVOKE SELECT ON TABLE workspace.grid.gold_daily_nem FROM \`nem_readers\`` for each table, then delete the group in **Settings → Identity and access → Groups**.

## What I learned
*(Write this yourself: 3–5 sentences about what a comment, a tag and a grant each do, and what the lineage graph showed you.)*

## Check your understanding
**Why grant access to a group instead of to each person?**

People join and leave, but a role such as "reads the dashboard" stays. With a group, you set the grants once and then only change who is in the group. With grants to individuals, you'd have to find and remove every grant when someone leaves, and one forgotten grant is a security hole.
