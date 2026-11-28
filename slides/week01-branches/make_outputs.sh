#!/bin/sh
# Replays the week 1 Friday branch commands on kitbook-practice and saves each output.
# Usage: sh make_outputs.sh PATH_TO_KITBOOK_PRACTICE_FILES OUTPUT_DIR
set -e
SRC="$1"
OUT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
mkdir -p "$OUT"
WORK="$(mktemp -d)/kitbook-practice"
mkdir -p "$WORK"
cp -R "$SRC"/. "$WORK"
cd "$WORK"
rm -rf .git bookings.csv

export GIT_AUTHOR_NAME="Jordan Lee" GIT_AUTHOR_EMAIL="jordan.lee@example.org"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
export GIT_CONFIG_GLOBAL=/dev/null
# Show branch names in git log, as a terminal does.
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=log.decorate GIT_CONFIG_VALUE_0=short
t=0
stamp() { t=$((t+3)); d="2027-01-15T10:$(printf %02d $t):00-05:00"; }
commit() { stamp; GIT_AUTHOR_DATE="$d" GIT_COMMITTER_DATE="$d" git commit -m "$1"; }
run() { name="$1"; shift; { echo "\$ $*"; "$@" 2>&1; } | sed "s#$WORK#~/kitbook-practice#g" > "$OUT/$name.txt"; }

git init -q -b main
git add .; commit "Add starting files" >/dev/null
echo "RAD-04,Handheld radio set 4,equipment" >> resources.csv
git add resources.csv; commit "Add handheld radio set 4" >/dev/null

run 01_switch_c git switch -c add-search
run 02_branch git branch
python3 - <<'PY'
from pathlib import Path
p = Path("kitbook.py"); s = p.read_text()
s = s.replace('''def book(''', '''def search(word):
    for resource in load_resources():
        if word.lower() in resource["name"].lower():
            print(f"{resource['code']:<8} {resource['type']:<10} {resource['name']}")


def book(''')
s = s.replace('''    if args[:1] == ["book"]''', '''    if args[:1] == ["search"] and len(args) == 2:
        search(args[1])
        return 0
    if args[:1] == ["book"]''')
s = s.replace("    python kitbook.py list\n", "    python kitbook.py list\n    python kitbook.py search WORD\n")
p.write_text(s)
PY
git add kitbook.py
{ echo '$ git add kitbook.py'; echo '$ git commit -m "Add a search command"'; commit "Add a search command"; } > "$OUT/03_commit_branch.txt"
run 04_search_branch python3 kitbook.py search radio
run 05_switch_main git switch main
run 06_search_main python3 kitbook.py search radio
run 07_graph git log --oneline --graph --all
run 08_merge_ff git merge add-search
run 09_graph_ff git log --oneline --graph --all
run 10_branch_d git branch -d add-search

git switch -q -c add-rooms
printf "RM-102,Briefing room B,room\nRM-210,Simulation lab,room\n" >> resources.csv
git add resources.csv
{ echo '$ git switch -c add-rooms'; echo '$ git add resources.csv'; echo '$ git commit -m "Add briefing room B and the simulation lab"'; commit "Add briefing room B and the simulation lab"; } > "$OUT/11_commit_rooms.txt"
git switch -q main
git switch -q -c fix-help-text
python3 - <<'PY'
from pathlib import Path
p = Path("kitbook.py"); s = p.read_text()
s = s.replace("Dates use the format YYYY-MM-DD, for example 2027-01-20.", "Dates use the format YYYY-MM-DD, for example 2027-01-20.\nThe end date is the last day of the booking.")
p.write_text(s)
PY
git add kitbook.py
{ echo '$ git switch main'; echo '$ git switch -c fix-help-text'; echo '$ git add kitbook.py'; echo '$ git commit -m "Explain that the end date is the last day of the booking"'; commit "Explain that the end date is the last day of the booking"; } > "$OUT/12_commit_help.txt"
git switch -q main
run 13_graph_two git log --oneline --graph --all
stamp; { echo '$ git switch main'; echo '$ git merge add-rooms'; GIT_COMMITTER_DATE="$d" git merge add-rooms; } | sed "s#$WORK#~/kitbook-practice#g" > "$OUT/14_merge_rooms.txt"
stamp; { echo '$ git merge --no-edit fix-help-text'; GIT_AUTHOR_DATE="$d" GIT_COMMITTER_DATE="$d" git merge --no-edit fix-help-text; } | sed "s#$WORK#~/kitbook-practice#g" > "$OUT/15_merge_commit.txt"
run 16_graph_merge git log --oneline --graph --all
run 17_show_merge git show --no-patch HEAD
run 18_branch_d2 git branch -d add-rooms fix-help-text
run 19_graph_final git log --oneline --graph
git log --format='%h %p %s' --all > "$OUT/commits.txt"
echo "Outputs written to $OUT"
