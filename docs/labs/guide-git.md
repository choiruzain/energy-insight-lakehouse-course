# Guide · Save your work to GitHub, step by step

Energy Insight Lakehouse, 14-day build. About 1 hour the first time (with installing Git), 5 minutes after that. For complete beginners. Use it at the end of any day to save that day's work.

*Claude (through Claude Code) helped build the structure of this document. Testing, structure adjustments and screenshots were done by the author, Choiru Za'in.*

## Goal
Save the work in your project folder as a **commit** and send it to your repository on **GitHub**. You type every command yourself and check the result before the next one.

## Skills this proves
- **Git basics:** status, staging, commits, history.
- **GitHub:** remotes and pushing.
- **Safe publishing:** checking for keys and personal details before anything leaves your computer.

## Builds on what you know
| If you've… | Today |
|---|---|
| Saved a file with **Save As** and a new name (`report-v2.docx`) | A **commit** is a saved version of the whole project, with a note saying what changed |
| Uploaded a file to Google Drive or OneDrive | **Push** sends your commits to GitHub; **pull** brings GitHub's commits down to your computer |

## Before you start
- **Git** on your computer: step 0 shows how to check, install and set it up.
- A **GitHub account** and a repository for this project (Day 1, "Before you start", shows how to make one).
- Your project folder, already linked to that repository. This guide uses `~/Documents/energy-insight-lakehouse-work`, the folder from Day 1: use your own folder's path wherever you see it.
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
cd ~/Documents/energy-insight-lakehouse-work

# Print the folder you are in, to be sure
pwd
```

**Check it worked:** run

```bash
git status -sb
```

You should see your project folder from `pwd`, then `## main...origin/main`. `main` is the one line of versions you work on; `origin/main` is GitHub's copy of it.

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

# Compare with GitHub: "ahead 3" means 3 commits only you have
git status -sb
```

**Check it worked:** run

```bash
git remote -v
```

You should see **your** repository's address. Before you push, check on GitHub whether the repository is **Private** or **Public** (the label next to its name): a push to a public repository is visible to everyone at once.

### 7. Push to GitHub (5 min)

```bash
# Send your new commits to GitHub
git push
```

The first time, Git may ask you to sign in to GitHub in the browser. Do that yourself.

**Check it worked:** run

```bash
git status -sb
```

You should see `## main...origin/main`, with no "ahead". Open your repository on GitHub: the newest commit message shows above the file list.

## Clean up and cost
- Nothing to clean up.
- Cost: **$0**.

## What I learned
*(Write this yourself: 3–5 sentences. Prompts: What is the difference between staging and committing? Why do you check for secrets before pushing, not after?)*

## Check your understanding
**"You pushed a password to GitHub by mistake. What do you do?"**
A good answer, from today's work: treat the password as stolen and **change it first**, because anyone may already have copied it; then remove it from the files and the history, and check the repository's visibility. Deleting the file in a new commit is not enough: the old commit still holds it. Better still, search your changes before every push (step 3).

## Sources
- Git documentation, `git status`, `git add`, `git commit`, `git push`: `https://git-scm.com/docs`
