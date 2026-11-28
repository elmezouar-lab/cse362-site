#!/bin/sh
# Replays the week 1 lab commands on kitbook-practice and saves each output.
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
t=0
commit() { t=$((t+7)); d="2027-01-14T13:$(printf %02d $t):00-05:00"; GIT_AUTHOR_DATE="$d" GIT_COMMITTER_DATE="$d" git commit -m "$1"; }
run() { name="$1"; shift; { echo "\$ $*"; "$@" 2>&1; } | sed "s#$WORK#~/kitbook-practice#g" > "$OUT/$name.txt"; }

run 01_init git init -b main
run 02_status_new git status
git add .
{ echo '$ git add .'; echo '$ git commit -m "Add starting files"'; commit "Add starting files"; } > "$OUT/03_first_commit.txt"

echo "RAD-04,Handheld radio set 4,equipment" >> resources.csv
run 04_status_modified git status
run 05_diff git diff
git add resources.csv
run 06_status_staged git status
run 07_diff_staged git diff --staged
{ echo '$ git commit -m "Add handheld radio set 4"'; commit "Add handheld radio set 4"; } > "$OUT/08_commit.txt"

echo "PRJ-02,Portable projector 2,equipment" >> resources.csv
printf "\nResource codes use a prefix for the type (VEH, RM, RAD, PRJ) and a number.\n" >> README.md
run 09_status_two git status
git add README.md
run 10_status_wrong_stage git status
run 11_unstage git restore --staged README.md
git add resources.csv
{ echo '$ git add resources.csv'; echo '$ git commit -m "Add portable projector 2"'; commit "Add portable projector 2"; } > "$OUT/12_commit_a.txt"
git add README.md
{ echo '$ git add README.md'; echo '$ git commit -m "Document the resource code format"'; commit "Document the resource code format"; } > "$OUT/13_commit_b.txt"
run 14_log_oneline git log --oneline
run 15_log git log -n 1

RADIO=$(git log --format=%h --grep="radio set 4")
FIRST=$(git log --format=%h --reverse | head -1)
PROJ=$(git log --format=%h --grep="projector 2")
run 16_show git show "$RADIO"
run 17_show_file git show "$FIRST":resources.csv
run 18_diff_commits git diff "$FIRST" HEAD -- resources.csv
run 19_restore_source git restore --source="$RADIO" resources.csv
run 20_status_after_restore git status
git add resources.csv
{ echo '$ git add resources.csv'; echo '$ git commit -m "Remove portable projector 2, which the unit no longer has"'; commit "Remove portable projector 2, which the unit no longer has"; } > "$OUT/21_commit_restore.txt"

python3 - <<'PY'
from pathlib import Path
p = Path("kitbook.py"); s = p.read_text()
p.write_text(s.replace('    print(f"Booked {code} from {start} to {end}.")\n', ''))
PY
run 22_status_accident git status
run 23_restore git restore kitbook.py
run 24_status_clean git status
run 25_log_final git log --oneline
echo "$FIRST $RADIO $PROJ" > "$OUT/ids.txt"
echo "Outputs written to $OUT"
