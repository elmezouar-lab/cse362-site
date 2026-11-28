"""Writes slides/week01-git-basics.qmd from the outputs of make_outputs.sh."""
from pathlib import Path

HERE = Path(__file__).parent
O = {p.stem: p.read_text().rstrip("\n") for p in (HERE / "outputs").glob("*.txt")}
FIRST, RADIO, PROJ = O["ids"].split()
LOG = O["14_log_oneline"].splitlines()[1:]
B = LOG[0].split()[0]
LOGF = [l.split()[0] for l in O["25_log_final"].splitlines()[1:]]


def code(name):
    return "```{.text}\n" + O[name] + "\n```\n"


def panel(wd, sa, repo, note=""):
    def col(title, items, cls=""):
        body = "".join(f"<li>{i}</li>" for i in items) or '<li class="empty">Empty</li>'
        return f'<div class="area {cls}"><div class="area-title">{title}</div><ul>{body}</ul></div>'
    out = '```{=html}\n<div class="state">' + col("Working directory", wd) + '<div class="arrow">→</div>' \
        + col("Staging area", sa) + '<div class="arrow">→</div>' + col("Repository", repo, "repo") + "</div>\n```\n"
    return out


def c(h, m):
    return f"<code>{h}</code> {m}"


files = ["<code>.gitignore</code>", "<code>README.md</code>", "<code>kitbook.py</code>", "<code>resources.csv</code>"]
first = [c(FIRST, "Add starting files")]
radio = [c(RADIO, "Add handheld radio set 4")] + first
changed = lambda f: f"<code>{f}</code> <span class='tag changed'>changed</span>"
staged = lambda f: f"<code>{f}</code> <span class='tag staged'>staged</span>"

S = []
S.append("""---
title: "Git Basics"
subtitle: "CSE362 Software Engineering and Professional Practice — Week 1 Lab"
---
""")
S.append("""## Configuring Git

```{.text}
$ git --version
$ git config --global user.name "Jordan Lee"
$ git config --global user.email "jordan.lee@example.org"
```

- `git --version` checks that Git is installed.
- The two `git config` commands set the author's name and email.
- Git records this name and email in every commit.
- `--global` applies the setting to every repository on the computer, so these commands are run once.
""")
S.append(f"""## Creating a Repository

{code("01_init")}
- `git init` turns the current folder into a repository by creating the hidden `.git` folder.
- `-b main` names the first branch `main`. Branches are introduced on Friday.

{panel([f + " <span class='tag'>untracked</span>" for f in files], [], ['<span class="empty">No commits yet</span>'])}""")
S.append(f"""## Reading the Output of git status

{code("02_status_new")}
- *Untracked file*: a file in the working directory that Git does not record yet.
- `git status` also suggests the next command, here `git add`.
""")
S.append(f"""## Recording the First Commit

{code("03_first_commit")}
- `git add .` stages every change in the current folder. The dot means "this folder".
- `git commit -m` records the staged changes. The text after `-m` is the commit message.
""")
S.append(f"""## State After the First Commit

{panel(files, [], first)}
- The repository now holds one commit, `{FIRST}`, containing all four files.
- The working directory matches that commit, and the staging area is empty.
""")
S.append(f"""## Changing a File

- A line for handheld radio set 4 is added to `resources.csv` in an editor.

{code("04_status_modified")}
- *Changes not staged for commit* lists changes that exist only in the working directory.

{panel([changed("resources.csv")], [], first)}""")
S.append(f"""## Viewing Uncommitted Changes

- *Diff*: a listing of the lines that differ between two versions of a file.

{code("05_diff")}
- A line starting with `+` was added. A line starting with `-` was removed.
- Lines without a sign are unchanged and are shown for context.
""")
S.append(f"""## Staging a Change

{code("06_status_staged")}
- `git add resources.csv` moved the change to the staging area.
- *Changes to be committed* is how `git status` lists the staging area.
- `git diff --staged` shows the staged lines, in the same format as `git diff`.

{panel([], [staged("resources.csv")], first)}""")
S.append(f"""## Committing the Staged Change

{code("08_commit")}
- The commit received the identifier `{RADIO}`.
- The working directory now matches the latest commit, and the staging area is empty again.

{panel([], [], radio)}""")
S.append(f"""## Two Changes in the Working Directory

- Two unrelated changes are waiting. Each should be recorded in its own commit, so that each commit contains one complete change.

{code("09_status_two")}
{panel([changed("README.md"), changed("resources.csv")], [], radio)}""")
S.append(f"""## Removing a Change from the Staging Area

{code("10_status_wrong_stage")}
- Here `README.md` was staged first by mistake.

```{{.text}}
{O["11_unstage"]}
```

- `git restore --staged` moves the change back to the working directory. The change itself is kept.
""")
S.append(f"""## Recording the Two Changes Separately

{code("12_commit_a")}
{code("13_commit_b")}
{panel([], [], [c(B, "Document the resource code format"), c(PROJ, "Add portable projector 2")] + radio)}""")
S.append(f"""## Viewing the History

{code("14_log_oneline")}
- `git log --oneline` lists one commit per line, newest first.
- `git log` without `--oneline` also shows the author and date of each commit:

{code("15_log")}""")
S.append(f"""## Viewing One Commit

{code("16_show")}
- `git show` displays a commit's details followed by the diff it introduced.
""")
S.append(f"""## Viewing an Earlier Version of a File

{code("17_show_file")}
- `git show {FIRST}:resources.csv` prints the file as it was in commit `{FIRST}`.
- The working directory does not change.
""")
S.append(f"""## Comparing Two Commits

{code("18_diff_commits")}
- `git diff {FIRST} HEAD` compares the first commit with the latest one.
- `HEAD` is Git's name for the latest commit.
- `-- resources.csv` limits the comparison to one file.
""")
S.append(f"""## Restoring an Earlier Version of a File

- The unit no longer has portable projector 2, so `resources.csv` should return to its version in commit `{RADIO}`.

{code("19_restore_source")}
{code("21_commit_restore")}
- `git restore --source` copies the earlier version into the working directory. The change is then staged and committed as usual.
- The history keeps every commit. Restoring adds a new commit and deletes nothing.
""")
S.append(f"""## An Unwanted Change

- A line in `kitbook.py` was deleted by mistake.

{code("22_status_accident")}
{panel([changed("kitbook.py")], [], [c(LOGF[0], "Remove portable projector 2, ..."), "…"])}""")
S.append(f"""## Undoing an Uncommitted Change

{code("23_restore")}
{code("24_status_clean")}
- `git restore kitbook.py` returns the file to its version in the latest commit.
- The discarded change cannot be recovered, because it was never committed.
- *Working tree* is Git's name for the working directory.
""")
S.append("""## Writing Commit Messages

- One question separates a useful message from a poor one: does the message say what changed and why?

| Poor message | Useful message |
|---|---|
| update | Add handheld radio set 4 |
| fix stuff | Reject bookings that end before they start |
| changes | Remove portable projector 2, which the unit no longer has |

: {tbl-colwidths="[30,70]"}

- The first line is a short summary, written as a command: "Add", not "Added".
- The reason is added when it is not obvious from the change itself.
""")
S.append("""## Lab Tasks

| Part | Content |
|---|---|
| B | Recording changes |
| C | One change per commit |
| D | Returning to earlier versions |
| E | Files that Git ignores |
| Check-off | History and two questions at the computer |

- Instructions: [Lab 1 on the course site](../labs/lab01.qmd)
""")
(HERE.parent / "week01-git-basics.qmd").write_text("\n".join(S))
print("written", len(S), "slides")
