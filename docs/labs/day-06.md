# Day 6 · Asset Bundle and CI/CD

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

Energy Insight Lakehouse, 14-day build. About 4 hours.

**Where this fits in the case** — So far you built the pipeline and the Job by clicking in Databricks. If someone changed a setting by mistake, nothing would show what it was before. Today the pipeline and the Job become code in your repository, and GitHub deploys that code for you every time you merge.

All steps were checked in Databricks Free Edition and GitHub on 22 December 2026.

## Goal
Describe `nem_quality` and `nem_daily` as code, deploy them with the Databricks CLI, then let GitHub Actions test and deploy on every merge to `main`. By the end of the day you have a **green GitHub Actions run**.

## Skills this proves
- **Databricks Asset Bundles** — the pipeline and the Job written as files.
- **CI/CD** — tests run on every change, and only tested code is deployed.
- **GitHub Actions** — a workflow with two jobs: test, then deploy.
- **DataOps** — secrets kept out of the code, and every change goes through a pull request.

## Builds on what you know
If you've used configuration as code (CloudFormation, Terraform) and Git: an Asset Bundle is the Databricks version. You describe what should exist in YAML files, and `databricks bundle deploy` makes Databricks match them.

## Before you start
- Day 5 finished, and `nem_quality` and `nem_daily` both run.
- Your work repository has `notebooks/nem_quality.py` (Day 3) and `notebooks/day04_check.py` (Day 4).
- Create today's Issue, inside your work repository folder: `gh issue create --title "Day 6: Asset Bundle and CI/CD" --body "What I build today"`.
- Cost today: **$0**.

**Today in one picture.** Your laptop → `git push` → pull request → **test** job → merge → **deploy** job → Databricks. You do the first deploy by hand from your laptop (steps 1–3). Then GitHub learns to do it (steps 4–6).

## Steps

### 1. Install the Databricks CLI and sign in (20 min)

**Why.** The CLI (command-line interface) lets your terminal talk to Databricks. You need it to check and deploy the bundle before handing that job to GitHub.

**1a. Install it.**

**Mac** (Homebrew, from Day 1):

```bash
# Add Databricks' own list of Homebrew formulas
brew tap databricks/tap
```

```bash
# Install the CLI
brew install databricks
```

If Homebrew answers `Refusing to load formula databricks/tap/databricks from untrusted tap`, it wants you to trust the formula first. It's Databricks' official one:

```bash
# Trust only this one formula
brew trust --formula databricks/tap/databricks
```

Then run `brew install databricks` again.

**Windows** (PowerShell):

```powershell
# Install the CLI
winget install Databricks.DatabricksCLI
```

Close and reopen PowerShell afterwards.

**Check it worked:**

```bash
# Print the version
databricks --version
```

You should see `Databricks CLI v1.32.0` or newer. The CLI may also suggest `databricks aitools install`. You don't need it today: press **Esc** or answer **n**.

**1b. Sign in.** You need your **workspace address**: copy the start of your Databricks browser address, from `https://` up to and including `.cloud.databricks.com`. Paste it in place of `WORKSPACE_ADDRESS` below, here and in step 4b.

```bash
# Sign the CLI in to your workspace (use your own address)
databricks auth login --host WORKSPACE_ADDRESS
```

1. It asks for a **profile name** and suggests one in square brackets. Press **Enter** to accept it. It becomes your default.
2. Your browser opens a Databricks page asking to let the **Databricks CLI** access your account. Click **Authorize**.
3. The terminal says the profile was **successfully saved**.

**Check it worked:**

```bash
# List your sign-ins
databricks auth profiles
```

You should see one line with **(Default)** after the name and **YES** under **Valid**.

**Why sign in this way?** `auth login` gives the CLI a short-lived sign-in that renews itself. There's no key for you to copy or lose. You'll make a long-lived key in step 4, only for GitHub, because GitHub can't click **Authorize**.

### 2. Describe the pipeline and the Job as code (45 min)

**2a. Get the three files.** Open `https://github.com/choiruzain/energy-insight-lakehouse-course` and click **docs** → **labs** → **solutions** → **day-06**. Download each file (**Download raw file**) and put it in your work repository:

| File | Where it goes |
|---|---|
| `databricks.yml` | the top folder of your work repository |
| `nem_quality.pipeline.yml` | a new folder `resources/` |
| `nem_daily.job.yml` | `resources/` |

Your repository now looks like this:

```
energy-insight-lakehouse-work/
├── databricks.yml
├── resources/
│   ├── nem_quality.pipeline.yml
│   └── nem_daily.job.yml
└── notebooks/
    ├── nem_quality.py
    └── day04_check.py
```

**2b. Read what each file says.** You don't need to change anything, but you should know what each part does.

`databricks.yml` is the bundle's front page:

```yaml
# Asset Bundle: the pipeline and the Job, described as code.
# The workspace address comes from your CLI sign-in or the DATABRICKS_HOST secret, never from this file.
bundle:
  name: energy_insight

include:
  - resources/*.yml

# Upload only the code the pipeline and Job run, not notes or screenshots
sync:
  paths:
    - notebooks

targets:
  prod:
    mode: production
    default: true
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${bundle.target}
```

- `include` pulls in every file in `resources/`.
- `sync` uploads only `notebooks/`. Your notes and screenshots stay on GitHub.
- A **target** is a place to deploy to. You have one, `prod`. A company would add `dev` and `test` targets that deploy the same code to other workspaces.
- `${workspace.current_user.userName}` is filled in at deploy time with your sign-in name, so your email never appears in the file.

`resources/nem_quality.pipeline.yml` is the Day 3 pipeline:

```yaml
# The Day 3 pipeline: Bronze -> checked -> Silver and rejected -> Gold daily.
resources:
  pipelines:
    nem_quality:
      name: nem_quality
      catalog: workspace
      schema: grid
      serverless: true
      photon: true
      channel: CURRENT
      configuration:
        nem.source_table: workspace.grid.bronze_nem
      libraries:
        - file:
            path: ../notebooks/nem_quality.py
```

Every line matches a setting you chose in the pipeline editor on Day 3. The `libraries` line is the important change: the pipeline will now run the copy of `nem_quality.py` **from your repository**.

`resources/nem_daily.job.yml` is the Day 4 Job:

```yaml
# The Day 4 Job: refresh the pipeline, then check for missing days.
resources:
  jobs:
    nem_daily:
      name: nem_daily
      max_concurrent_runs: 1
      # Same as the Job you built on Day 4: start fast on serverless
      performance_target: PERFORMANCE_OPTIMIZED
      # Daily, but paused: it only runs when you click Run now
      triggers:
        - pause_status: PAUSED
          periodic:
            interval: 1
            unit: DAYS
      # Email whoever deployed the bundle if a run fails
      email_notifications:
        on_failure:
          - ${workspace.current_user.userName}
      tasks:
        - task_key: refresh_pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.nem_quality.id}
        - task_key: check_missing_days
          depends_on:
            - task_key: refresh_pipeline
          notebook_task:
            notebook_path: ../notebooks/day04_check.py
```

- `triggers` is the daily schedule, still **paused**.
- `on_failure` sends the failure email to you.
- `${resources.pipelines.nem_quality.id}` points the first task at the pipeline in the other file. You never type the pipeline's ID here.

**2c. Keep the CLI's working folder out of Git.** Open `.gitignore` in your work repository and add this line at the end:

```
.databricks/
```

The CLI keeps temporary files in `.databricks/`. They belong to your laptop, not to the repository.

**Check it worked:**

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Check the bundle files for mistakes
databricks bundle validate
```

You should see `Name: energy_insight`, `Target: prod` and, on the last line, `Validation OK!`.

### 3. Bind, deploy and run (45 min)

**Why bind first.** A plain deploy would **create a second** `nem_quality` and a second `nem_daily` next to the ones you built. **Binding** tells the bundle: "this file describes *that* existing pipeline". After binding, a deploy updates your existing ones and keeps their run history.

**3a. Find the pipeline's ID.** **Jobs & Pipelines** → `nem_quality`. In **Pipeline details**, click the copy icon next to **Pipeline ID** (2).

![The nem_quality page after today's deploy: 1 the Managed by energy_insight banner, 2 Pipeline ID with its copy icon](img/day-06/02a-pipeline-id.jpg)

The banner (1) won't be there yet. It appears after step 3c.

```bash
# Bind the bundle's nem_quality to your existing pipeline
databricks bundle deployment bind nem_quality PIPELINE_ID --auto-approve
```

Put your copied ID in place of `PIPELINE_ID`. You should see `Successfully bound pipeline`.

**3b. Find the Job's ID.**

```bash
# List your Jobs: the number on the left is the ID
databricks jobs list
```

```bash
# Bind the bundle's nem_daily to your existing Job
databricks bundle deployment bind nem_daily JOB_ID --auto-approve
```

Put the number from the list in place of `JOB_ID`. You should see `Successfully bound job`.

**3c. Deploy.**

```bash
# Make Databricks match the files
databricks bundle deploy
```

You should see:

```
Updated pipelines.nem_quality
Updated jobs.nem_daily
Resources: 0 created, 2 changed, 0 deleted, 0 unchanged
```

`0 created` is the line to check. If it says `2 created`, the binding didn't work, and you now have copies: tell your instructor before going on.

If you see `This job has multiple triggers configured via 'triggers'`, your job file has `trigger:` (one schedule) instead of `triggers:` (a list). Use the file from the course as it is.

**3d. Run it through the bundle.**

```bash
# Run the Job and wait for it to finish
databricks bundle run nem_daily
```

It takes about 2 minutes. The last line should end in `TERMINATED SUCCESS`.

**Check it worked:** open **Jobs & Pipelines** → `nem_daily`.

![nem_daily after the deploy: 1 the Managed by energy_insight prod banner, 2 the Job ID, 3 the schedule, still Every day, Paused](img/day-06/03a-job-managed.jpg)

1. The banner says the Job is **managed by** the bundle. If you edit the Job here, the next deploy puts it back to what the files say. From now on, change the files, not the page.
2. The **Job ID** is the one you bound.
3. The schedule is still **Paused**.

### 4. Give GitHub a token and the workspace address (20 min)

**Why.** In step 6, GitHub deploys for you. It needs to sign in to Databricks, but it can't click **Authorize**. So you make a **token**, a long password just for programs, and store it as a GitHub **secret**. GitHub hands a secret to your workflow but never shows it again, not even to you.

**4a. Create the token in Databricks.** Your picture (top right) → **Settings** → **Developer** (1) → **Manage** next to **Access tokens** (2).

![Settings: 1 Developer, 2 Manage next to Access tokens](img/day-06/05a-developer.jpg)

Click **Generate new token** (1).

![The Access tokens page: 1 Generate new token](img/day-06/05b-token-list.jpg)

Fill in the form:

![Generate new token: 1 Name, 2 Lifetime, 3 Auto-scope tokens, 4 Generate](img/day-06/05c-token-form.jpg)

1. **Name:** `github-actions`, so you know later what it's for.
2. **Lifetime (days):** `90`. After that the token stops working, and so do the deploys. Make a new one then.
3. **Auto-scope tokens:** switch **On**. The form won't generate a token with no scopes. Auto-scope lets the token do everything for its first 30 days, then keeps only what it actually used: here, deploying.
4. Click **Generate**. **Copy** the token, then click **Done**.

Don't screenshot the dialog that shows the token, and don't paste the token anywhere except the next command.

**4b. Store it in GitHub.**

```bash
# Store the token as a secret (paste it when asked)
gh secret set DATABRICKS_TOKEN
```

At `? Paste your secret`, press **Cmd + V** (Windows: right-click), then **Enter**. Nothing shows as you paste. That's on purpose.

```bash
# Store your workspace address as a second secret (use your own address)
gh secret set DATABRICKS_HOST --body "WORKSPACE_ADDRESS"
```

Then copy any ordinary word, so the token isn't left on your clipboard.

**Check it worked:**

```bash
# List the secret names (never the values)
gh secret list
```

![gh secret list shows DATABRICKS_HOST and DATABRICKS_TOKEN](img/day-06/05-secret-list.png)

If the list opens in a viewer ending in `(END)`, press **q** to close it.

### 5. Add a deploy job to GitHub Actions (30 min)

Your repository already has `.github/workflows/tests.yml`, which runs the tests on every push. Open it and add this at the end. It's also in the course's **solutions/day-06** as `deploy-job.yml`. Keep the two spaces at the start of `deploy:`, so it lines up with `test:`.

```yaml
  deploy:
    # Only after the tests pass, and only for pushes to main: a merged pull request, or a direct push
    needs: test
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # Pinned to the CLI version this bundle was tested with
      - uses: databricks/setup-cli@v1.32.0
      # The address and token come from GitHub secrets, never from the repo
      - run: databricks bundle validate
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_TOKEN: ${{ secrets.DATABRICKS_TOKEN }}
      - run: databricks bundle deploy
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_TOKEN: ${{ secrets.DATABRICKS_TOKEN }}
```

**What each part does:**

| Line | Why |
|---|---|
| `needs: test` | No deploy unless the tests pass. Broken code never reaches Databricks. |
| `if: ... refs/heads/main` | Deploy only from `main`. A pull request runs the tests but not the deploy, so unreviewed code never reaches Databricks. A direct push to `main` would also deploy, which is one more reason to always use a pull request. |
| `setup-cli@v1.32.0` | The same CLI version you tested with. A new release can't change the deploy without you noticing. |
| `secrets.DATABRICKS_...` | The token and address come from step 4. They never appear in the file or the log. |

### 6. Commit, merge and watch the green run (45 min)

**6a. Open a pull request.** Put your notes and redacted screenshots in `notes/day-06/` first.

```bash
# Open your work repository
cd ~/Documents/energy-insight-lakehouse-work
```

```bash
# Start from an up-to-date main (your new files come with you)
git switch main
```

```bash
# Bring down the latest work
git pull --ff-only
```

```bash
# One branch for today
git switch -c day-06
```

```bash
# Stage today's files only
git add databricks.yml resources .gitignore .github/workflows/tests.yml notes/day-06
```

```bash
# Check the list: no .databricks folder, no token
git status --short
```

```bash
# Save the change
git commit -m "Day 6: Asset Bundle and CI/CD deploy"
```

```bash
# Publish the branch
git push -u origin day-06
```

```bash
# Open one pull request
gh pr create --base main --fill
```

```bash
# Wait for the checks
gh pr checks --watch
```

You should see **test** pass and **deploy** skipped. Skipped is right: this is a pull request, not `main`.

**6b. Merge.** Merging puts the change on `main`, and that starts the deploy.

```bash
# Merge the pull request
gh pr merge --merge --delete-branch
```

**6c. Watch the deploy.**

Wait about 15 seconds for GitHub to start the run, then:

```bash
# Pick the running workflow and follow it until it finishes
gh run watch
```

It lists the runs in progress. Choose the one called **Merge pull request #...** from **main**, and press **Enter**.

Then open it in the browser: your work repository → **Actions** → the newest run.

![The run on main: 1 test, then deploy, both green, 2 Status Success](img/day-06/06-green-run.jpg)

1. **test** ran first, then **deploy**: the line between them is `needs: test`.
2. **Success.** That's today's proof.

You may also see yellow **Node.js 20 is deprecated** warnings under **Annotations**. They come from GitHub's own standard actions, not from your code, and don't affect the run.

**Check it worked:** click **deploy** → **Run databricks bundle deploy**. It shows `0 created, 2 changed`. GitHub updated your pipeline and Job; it didn't make copies.

### 7. Fill proof link, built and learned (15 min)

First find the two values you need:

```bash
# List your Issues and note today's number (the first column)
gh issue list --state all
```

```bash
# Print the link to the green run on main
gh run list --branch main --limit 1 --json url -q '.[0].url'
```

```bash
# Close today's Issue with the evidence
gh issue close NUMBER --comment 'Proof: <run link>
Built: <your results>
Learned: <three to five sentences>'
```

Put your real number in place of `NUMBER` and your link in place of the text in `< >`. If you leave the word `NUMBER`, GitHub answers `invalid issue format: "NUMBER"` and nothing is closed.

**Check it worked:** the Issue shows **Closed**, and the run link opens when you're signed out.

### On your own server (optional, 30 min)

Uses the Day 0 Oracle VM. Pull the repository on the VM and run pytest there: the same tests pass on your laptop, in GitHub Actions and on your own server.

## Clean up and cost
- Free Edition and GitHub Actions on a public repository cost $0.
- The token expires after 90 days, and deploys then fail with an authentication error. Make a new token (step 4a) and run `gh secret set DATABRICKS_TOKEN` again.
- To stop GitHub deploying, delete the token in **Settings** → **Developer** → **Access tokens**.
- **Don't** run `databricks bundle destroy` on this bundle. It deletes the pipeline and the Job you built on Days 3 and 4, and the pipeline's tables can be lost or left behind with nothing to refresh them.

## What I learned
*(Write this yourself: 3–5 sentences about what an Asset Bundle is, why you bound instead of creating, and why the deploy runs only on `main`.)*

## Check your understanding
**Why does the deploy job run only after a merge to `main`, and not on every pull request?**

A pull request is a proposal that nobody has reviewed yet. If it deployed, unreviewed code would change the live pipeline before anyone had looked at it. Deploying only from `main`, and only after the tests pass, means the normal way to change Databricks is a reviewed, tested merge. (GitHub also doesn't give your secrets to pull requests from other people's copies of your repository, so a stranger can't use your token.)
