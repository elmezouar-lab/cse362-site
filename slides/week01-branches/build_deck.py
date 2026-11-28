"""Writes slides/week01-branches.qmd from the outputs of make_outputs.sh.

Every command and output on the slides is copied from outputs/, so the
commit identifiers on the slides match a real run of the commands.
"""
from pathlib import Path

HERE = Path(__file__).parent
O = {p.stem: p.read_text().rstrip("\n") for p in (HERE / "outputs").glob("*.txt")}


def commit_id(words):
    """Short identifier of the commit whose message contains `words`."""
    return next(l.split()[0] for l in O["commits"].splitlines() if words in l)


A = commit_id("Add starting files")
B = commit_id("handheld radio set 4")
S = commit_id("search command")
R = commit_id("briefing room B")
H = commit_id("end date is the last day")
M = commit_id("Merge branch")

RED = "#A6192E"
DX, DY, FONT = 125, 80, 19


def graph(nodes, edges, refs, head):
    """Draw a commit graph.

    nodes: {id: (col, row)}, row 0 is the main line, row 1 is below it.
    edges: [(child, parent)].
    refs:  {id: [branch names]}; labels sit above row 0 and row -1 nodes, below row 1 nodes.
    head:  name of the branch HEAD points to.
    """
    x = lambda col: 70 + col * DX
    y = lambda row: row * DY
    out = []
    for child, parent in edges:
        (c1, r1), (c2, r2) = nodes[child], nodes[parent]
        mid = (x(c1) + x(c2)) / 2
        out.append(f'<path d="M{x(c2)},{y(r2)} C{mid},{y(r2)} {mid},{y(r1)} {x(c1)},{y(r1)}" stroke="#888" stroke-width="3" fill="none"/>')
    for h, (col, row) in nodes.items():
        out.append(f'<circle cx="{x(col)}" cy="{y(row)}" r="15" fill="#fff" stroke="#444" stroke-width="3"/>')
        out.append(f'<text x="{x(col)}" y="{y(row) + 40}" text-anchor="middle" font-family="monospace" font-size="{FONT - 2}" fill="#2b4a9c">{h}</text>')
    top, bottom = -60, 60
    placed = []  # (level, side, left, right) of labels already drawn
    lines = []   # connectors from labels to commits, drawn under the labels
    for h, names in sorted(refs.items(), key=lambda kv: nodes[kv[0]]):
        col, row = nodes[h]
        below = row > 0
        level = 0
        for name in names:
            label = f"HEAD → {name}" if name == head else name
            w = 0.62 * FONT * len(label) + 20
            left, right = x(col) - w / 2, x(col) + w / 2
            while any(l == level and sd == below and a < right + 6 and left < b + 6 for l, sd, a, b in placed):
                level += 1
            placed.append((level, below, left, right))
            yy = y(row) + 74 + level * 32 if below else y(row) - 32 - level * 32
            fill, stroke, tc = (RED, RED, "#fff") if name == head else ("#e9ecef", "#999", "#222")
            out.append(f'<rect x="{left}" y="{yy - 20}" width="{w}" height="28" rx="5" fill="{fill}" stroke="{stroke}"/>')
            out.append(f'<text x="{x(col)}" y="{yy}" text-anchor="middle" font-family="monospace" font-size="{FONT}" fill="{tc}">{label}</text>')
            if not below:
                lines.append(f'<line x1="{x(col)}" y1="{yy + 8}" x2="{x(col)}" y2="{y(row) - 15}" stroke="#999" stroke-width="2"/>')
            top, bottom = min(top, yy - 26), max(bottom, yy + 14)
            level += 1
    top = min(top, min(y(r) for _, r in nodes.values()) - 30)
    bottom = max(bottom, max(y(r) for _, r in nodes.values()) + 50)
    # A fixed width keeps one scale on every slide; the drawing is centred in it.
    used = x(max(c for c, _ in nodes.values())) + 70
    width = 480
    shift = (width - used) / 2
    out = [f'<g transform="translate({shift},0)">'] + lines + out + ["</g>"]
    svg = (f'<svg viewBox="0 {top} {width} {bottom - top}" class="cgraph" xmlns="http://www.w3.org/2000/svg">'
           + "".join(out) + "</svg>")
    return "```{=html}\n" + svg + "\n```\n"


def code(*names):
    return "\n".join("```{.text}\n" + O[n] + "\n```\n" for n in names)


def slide(title, top, bullets, picture=None):
    """Commands and outputs across the top; bullets and the graph side by side below."""
    if picture is None:
        return f"## {title}\n\n{top}\n{bullets}\n"
    return (f"## {title}\n\n{top}\n:::: {{.columns}}\n::: {{.column width=\"52%\"}}\n{bullets}\n:::\n"
            f"::: {{.column width=\"48%\"}}\n{picture}:::\n::::\n")


two = {A: (0, 0), B: (1, 0)}
three = {A: (0, 0), B: (1, 0), S: (2, 0)}
e2, e3 = [(B, A)], [(B, A), (S, B)]
fork = dict(three, **{R: (3, 0), H: (3, 1)})
e_fork = e3 + [(R, S), (H, S)]
merged = dict(fork, **{M: (4, 0)})
e_merged = e_fork + [(M, R), (M, H)]
# Smaller graphs for slides with less room: only the last commits.
g_tail = {k: (c - 2, r) for k, (c, r) in merged.items() if c >= 2}

SL = ["""---
title: "Branches and Merges"
subtitle: "CSE362 Software Engineering and Professional Practice — Week 1 Company Session"
---
""",
"""## Working on Two Changes at Once

- Two developers change Kitbook in the same week.
  - One adds a new feature, which takes several days.
  - The other fixes a small error in the help text.
- The fix should reach users without waiting for the unfinished feature.
- Meanwhile, the shared version of the code must keep working at every moment.
- Git supports this situation with branches.
""",
slide("Branch", "", """
- *Branch*: a named line of development. Technically, a branch is a label that points to one commit.
- `main` is the branch created by `git init`. It holds the shared, working version of the project.
- *HEAD*: Git's marker for the branch currently in use. A new commit is added to that branch.
""", graph(two, e2, {B: ["main"]}, "main")),
slide("Creating and Switching to a Branch", code("01_switch_c", "02_branch"), """
- `git switch -c add-search` creates the branch `add-search` and switches to it.
- `git branch` lists the branches. The `*` marks the branch in use.
""", graph(two, e2, {B: ["add-search", "main"]}, "add-search")),
slide("Committing on a Branch", code("03_commit_branch"), """
- The new commit is added to `add-search` only.
- The label `add-search` moves to the new commit. The label `main` stays where it was.
""", graph(three, e3, {S: ["add-search"], B: ["main"]}, "add-search")),
slide("Running the Branch Version", code("04_search_branch"), """
- On `add-search`, the program has the new `search` command.
- The command prints every resource whose name contains the search word.
"""),
slide("Switching Back to main", code("05_switch_main"), """
- `git switch main` moves HEAD to `main`.
- Git also changes the files on disk to their version in the commit that `main` points to.
- The commit on `add-search` is unchanged. Switching back to `add-search` restores its version of the files.
""", graph(three, e3, {S: ["add-search"], B: ["main"]}, "main")),
slide("Running the main Version", code("06_search_main"), """
- On `main`, `kitbook.py` has no `search` command yet, so the program prints its usage text.
"""),
slide("Viewing All Branches", code("07_graph"), """
- `--graph` draws the lines between commits.
- `--all` includes every branch, not only the branch in use.
- The names in brackets show where each branch label points.
"""),
slide("Fast-Forward Merge", code("08_merge_ff"), """
- *Merge*: combining the commits of another branch into the branch in use.
- `main` had no new commits since `add-search` started, so Git only moves the label `main` forward.
- *Fast-forward*: a merge that creates no new commit.
""", graph(three, e3, {S: ["main", "add-search"]}, "main")),
slide("Deleting a Merged Branch", code("10_branch_d"), """
- `git branch -d` deletes only the label. The commits stay in the history of `main`.
- Git refuses to delete with `-d` a branch whose commits are not merged yet.
""", graph(three, e3, {S: ["main"]}, "main")),
slide("A Branch for New Rooms", code("11_commit_rooms"), """
- The branch `add-rooms` starts from the commit that `main` points to.
- Its commit changes `resources.csv` only.
""", graph({k: v for k, v in g_tail.items() if k in (S, R)}, [(R, S)], {R: ["add-rooms"], S: ["main"]}, "add-rooms")),
slide("A Branch for the Help Text", code("12_commit_help"), """
- `fix-help-text` also starts from the commit that `main` points to.
- Its commit changes `kitbook.py` only.
- The two branches now each have a commit that the other does not have.
""", graph({k: v for k, v in g_tail.items() if k in (S, R, H)}, [(R, S), (H, S)], {R: ["add-rooms"], H: ["fix-help-text"], S: ["main"]}, "fix-help-text")),
slide("Merging the First Branch", code("14_merge_rooms"), """
- `main` had not moved, so this merge is a fast-forward too.
- `main` now contains the new rooms, but not the help-text fix.
""", graph({k: v for k, v in g_tail.items() if k in (S, R, H)}, [(R, S), (H, S)], {R: ["main", "add-rooms"], H: ["fix-help-text"]}, "main")),
slide("Merge Commit", code("15_merge_commit"), """
- Each branch has a commit the other does not have, so a fast-forward is not possible.
- Git records a *merge commit*: a commit with two parents.
- `--no-edit` keeps the default commit message.
""", graph(g_tail, [(R, S), (H, S), (M, R), (M, H)], {M: ["main"], H: ["fix-help-text"]}, "main")),
slide("Reading a Merge in the History", code("16_graph_merge", "17_show_merge"), """
- The line `Merge:` lists the two parents of the merge commit.
"""),
"""## Naming Branches

- One question separates a useful branch name from a poor one: does the name say what the work is?

| Poor name | Useful name |
|---|---|
| test | add-search |
| jordan | fix-help-text |
| new-stuff | add-waitlist |

- Names use lower case and hyphens, and describe one piece of work.
- A branch is deleted after it is merged.
""",
"""## Exercise Tasks

| Part | Content |
|---|---|
| A | A feature on a branch |
| B | A fast-forward merge |
| C | Two branches and a merge commit |
| D | Reading the history and deleting branches |
| Check-off | History graph, answers and two questions at the computer |

- Instructions: [Week 1 Friday exercise on the course site](https://elmezouar-lab.github.io/cse362-site/labs/week01-friday.html)
"""]
(HERE.parent / "week01-branches.qmd").write_text("\n".join(SL))
print("written", len(SL) - 1, "slides")
