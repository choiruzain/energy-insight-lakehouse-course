# Guide · Save your work to GitHub, step by step

Energy Insight Lakehouse, 14-day build. About 1 hour the first time (with installing Git), 5 minutes after that. For complete beginners. Use it at the end of any day to save that day's work.

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

## Goal
Save the work in your project folder as a **commit**, send it to your repository on **GitHub**, and bring it into the `main` branch with a **pull request**. You type every command yourself and check the result before the next one.

## Skills this proves
- **Git basics:** status, staging, commits, history.
- **Branches:** working on a branch, then merging it into `main`.
- **GitHub:** remotes, pushing, pull requests.
- **Safe publishing:** checking for keys and personal details before anything leaves your computer.

## Builds on what you know
| If you've… | Today |
|---|---|
| Saved a file with **Save As** and a new name (`report-v2.docx`) | A **commit** is a saved version of the whole project, with a note saying what changed |
| Kept a draft copy before changing a document | A **branch** is a separate line of versions in the **same folder**: you work on it without touching `main` |
| Uploaded a file to Google Drive or OneDrive | **Push** sends your commits to GitHub; **pull** brings GitHub's commits down to your computer |
| Asked a colleague to review a document before it's final | A **pull request** asks to merge a branch into `main`, and shows every change for review |

## Before you start
- **Git** on your computer: step 0 shows how to check, install and set it up.
- A **GitHub account** and a repository for this project (Day 1, "Before you start", shows how to make one).
- Your project folder, already linked to that repository. This guide uses `~/Downloads/12-Projects/2026-12_energy-insight-lakehouse`: use your own folder's path wherever you see it.
- Cost: **$0**.

## Steps

### 0. Install and set up Git (first time only, 15 min)
**Check whether Git is already installed.** Open **Terminal** (Mac: Cmd + Space, type Terminal) or **PowerShell** (Windows):

```bash
# Print Git's version; if Git is installed you see something like "git version 2.50.1"
git --version
```

If you see a version number, skip to **Set your name and email** below. If not, install it:

**Mac**

```bash
# Install Apple's command line tools, which include Git
xcode-select --install
```

A window asks to install the tools: click **Install** and accept Apple's licence. It takes 5–15 minutes. On a Mac, simply typing `git --version` without Git installed also opens this window.

**Windows**
1. Open `https://git-scm.com/downloads` → **Windows** → download the installer.
2. Run it and keep the suggested settings on every screen. It installs **Git**, **Git Bash** (a terminal where this guide's commands work as written) and the **Git Credential Manager** (signs you in to GitHub in the browser).
3. Close and reopen PowerShell, then run this again:

   ```bash
   git --version
   ```

**Linux (Ubuntu)**

```bash
# Refresh the software list, then install Git
sudo apt update && sudo apt install -y git
```

**Check it worked:** run

```bash
git --version
```

You should see a version number, such as `git version 2.50.1`.

**Set your name and email.** Every commit records who made it. Set this once per computer:

```bash
# The name shown on your commits
git config --global user.name "Your Name"

# The email on your commits: use GitHub's private "noreply" address to keep your real email out of public history
git config --global user.email "YOUR_NOREPLY_EMAIL"

# Name the first branch of new projects "main", as GitHub does
git config --global init.defaultBranch main

# Show your settings to check them
git config --global --list
```

In place of `YOUR_NOREPLY_EMAIL`, use your GitHub noreply address: a number, a plus sign, your user name, then `users.noreply.github.com` after the at sign. Find it on GitHub: your picture (top right) → **Settings** → **Emails** → tick **Keep my email addresses private**. The address is shown there.

**Sign in to GitHub from your computer.** The first `git push` (step 7) asks you to sign in. On Windows the Credential Manager opens the browser for you. On a Mac, the easiest way is GitHub's own tool, **GitHub CLI**:

```bash
# Install GitHub CLI with Homebrew (if you use Homebrew; otherwise download it from https://cli.github.com)
brew install gh

# Sign in: choose GitHub.com, HTTPS, "Login with a web browser", then type the code it shows into the browser
gh auth login
```

GitHub doesn't accept your account password for `git push`: it needs a browser sign-in like this, or a token. Never paste a token into a file in your project.

**Check it worked:** run

```bash
gh auth status
```

You should see **Logged in to github.com**.

### 1. Go to your project folder and see where you are (5 min)

```bash
# Go into the project folder (change the path to yours)
cd ~/Downloads/12-Projects/2026-12_energy-insight-lakehouse

# Print the folder you are in, to be sure
pwd

# List the branches: the one with * is the one you are on
git branch
```

**Check it worked:** run

```bash
pwd
git branch
```

You should see your project folder, then something like:

```text
  main
* sprint-kit
```

A branch is **not a separate folder**. Both `main` and `sprint-kit` live in this one folder; the files you see belong to the branch marked `*`. To move to another branch you would type `git switch main`, and the files in the folder change to that branch's version.

![git branch shows main and * sprint-kit; pwd prints the project folder; the prompt shows git:(sprint-kit) ✗](img/guide-git/g-01-branch.png)

Some terminals (for example zsh with the oh-my-zsh theme) also show the branch in the prompt: `git:(sprint-kit)`. A **✗** after it means the folder has **uncommitted changes**; it disappears once everything is committed.

### 2. See what changed since your last commit (5 min)

```bash
# Short list of changed files: M = modified, A = added, ?? = new and not yet tracked
git status -s

# How many lines changed in each file
git diff --stat
```

**Check it worked:** you see the files you expected to change today, and nothing you don't recognise.

### 3. Check for secrets before anything leaves your computer (5 min)
Everything you push can end up public. Search your changes for keys, passwords, tokens and account details:

```bash
# Search the changed lines for words that often sit next to a secret
git diff | grep -n -i -E "password|secret|token|api[_-]?key|BEGIN .*PRIVATE KEY"

# Search for your cloud account's details (put your own account name and IP in the quotes)
git diff | grep -n -E "YOUR_ACCOUNT_NAME|YOUR_PUBLIC_IP|ocid1\."

# New files are not in "git diff" yet: list them and open any you're unsure about
git status -s | grep '^??'
```

**Check it worked:** the two searches print nothing, or only harmless lines (such as the word "token" in an explanation). Screenshots: open each new image and check that emails, account names, IDs and IP addresses are blacked out.

**If you find a secret:** remove it from the file before going on. Never "fix it later": once pushed, it is in the history.

### 4. Choose what goes into the commit (5 min)
**Staging** means putting files in the box for the next commit. You choose them by name, so nothing goes in by accident.

```bash
# Make the notebooks folder with a short README (first time only)
mkdir -p notebooks
echo "# Notebooks" > notebooks/README.md

# Stage the files for this commit (list your own files and folders)
git add docs/labs/day-00.md docs/labs/img notebooks/README.md

# Check what is staged (first column) and what is not (second column)
git status -s
```

**Check it worked:** the files you want show a letter in the **first** column (`M ` or `A `). Anything you don't want in the commit still shows `??` or ` M`.

**To take a file out of the box:** `git restore --staged FILE`. The file itself is not changed.

### 5. Commit: save the version (5 min)

```bash
# Save the staged files as one version, with a message saying what changed and why
git commit -m "Finish Day 0 lab with screenshots"

# Show the last three commits, newest first
git log --oneline -3
```

**Check it worked:** run

```bash
git log --oneline -3
```

You should see your new commit at the top, with a short code such as `f1ec489` in front of it. That code is the commit's ID.

A good message says **what** changed in the first line (under about 70 characters). If you need more, leave out `-m` and Git opens an editor for a longer message.

> Screenshot: `g-02-commit.png`. The output of `git log --oneline -3`.

### 6. Check where your work will go (5 min)

```bash
# Show the GitHub address this folder sends to ("origin" is its nickname)
git remote -v

# Ask GitHub what's new, without changing your files
git fetch origin

# Compare your branch with GitHub: "ahead 3" means 3 commits only you have
git status -sb
```

**Check it worked:** run

```bash
git remote -v
```

You should see **your** repository's address. Before you push, check on GitHub whether the repository is **Private** or **Public** (the label next to its name): a push to a public repository is visible to everyone at once.

### 7. Push your branch to GitHub (5 min)

```bash
# Send the branch to GitHub; -u links your branch to GitHub's copy, so next time "git push" is enough
git push -u origin sprint-kit
```

The first time, Git may ask you to sign in to GitHub in the browser. Do that yourself.

**Check it worked:** the last lines say `* [new branch] sprint-kit -> sprint-kit`. Then run

```bash
git status -sb
```

You should see `## sprint-kit...origin/sprint-kit`, with no "ahead".

### 8. Open a pull request on GitHub (10 min)
A pull request (PR) asks to merge your branch into `main`. Do it in the browser, so you can see every change:

1. Open your repository on GitHub. A yellow bar says **sprint-kit had recent pushes** → click **Compare & pull request**. (No bar? **Pull requests** tab → **New pull request** → base: `main`, compare: `sprint-kit`.)
2. **Title:** one line saying what the branch adds. **Description:** a short list of the changes, and what you checked (tests, secrets search).
3. **Create pull request**.
4. Open the **Files changed** tab and read through it. This is your last look before the work joins `main`.
5. When you're happy: **Merge pull request** → **Confirm merge**.

> Screenshot: `g-03-pull-request.png`. The pull request page with its title and the green Merge button.

**Check it worked:** the pull request shows a purple **Merged** label.

### 9. Bring the merged main back to your computer (5 min)
The merge happened on GitHub, so your computer's `main` is now behind:

```bash
# Switch to the main branch (the files in the folder change to main's version)
git switch main

# Download and apply the new commits from GitHub
git pull

# Check the merge is there
git log --oneline -3
```

**Check it worked:** run

```bash
git log --oneline -3
```

You should see the merge at the top (for example `Merge pull request #1 from …/sprint-kit`).

![git switch main: Switched to branch 'main'; Your branch is ahead of 'origin/main' by 2 commits](img/guide-git/g-04-switch-main.png)

**If `git switch main` says "Your branch is ahead of 'origin/main' by 2 commits (use "git push"…)":** your computer's `main` has commits that GitHub's `main` doesn't yet. If those commits are also on the branch in your pull request, **don't push**: merge the pull request first (step 8), then `git pull`, and `main` is level with GitHub. Git's hints are suggestions, not instructions; check what they would do first. This message also uses Git's *last known* view of GitHub; `git fetch` refreshes it.

To keep working on the branch afterwards, `git switch sprint-kit`. Or start a new branch for the next piece of work: `git switch -c day-01`.

## Clean up and cost
- Nothing to clean up. A branch that has been merged can be deleted on GitHub (the PR page offers a **Delete branch** button) and on your computer with the command below. Deleting a merged branch loses nothing: its commits are in `main`.

```bash
# Delete the merged branch on your computer
git branch -d sprint-kit
```
- Cost: **$0**.

## What I learned
*(Write this yourself: 3–5 sentences. Prompts: What is the difference between staging and committing? Why is a branch not a folder? Why do you check for secrets before pushing, not after?)*

## Check your understanding
**"You pushed a password to GitHub by mistake. What do you do?"**
A good answer, from today's work: treat the password as stolen and **change it first**, because anyone may already have copied it; then remove it from the files and the history, and check the repository's visibility. Deleting the file in a new commit is not enough: the old commit still holds it. Better still, search your changes before every push (step 3).

## Sources
- Git documentation, `git status`, `git add`, `git commit`, `git push`: `https://git-scm.com/docs`
- GitHub Docs, creating a pull request: `https://docs.github.com/en/pull-requests`
