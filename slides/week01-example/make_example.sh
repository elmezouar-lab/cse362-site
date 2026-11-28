#!/bin/sh
# Rebuilds the example history of kitbook-practice shown on the week 1 slides.
# Usage: sh make_example.sh PATH_TO_KITBOOK_PRACTICE_FILES OUTPUT_DIR
set -e
SRC="$1"
OUT="$2"
WORK="$(mktemp -d)"
cp -R "$SRC"/. "$WORK"
cd "$WORK"
rm -rf .git bookings.csv

export GIT_AUTHOR_NAME="Mariam El Mezouar" GIT_AUTHOR_EMAIL="mariam.el-mezouar@rmc.ca"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

git init -q -b main
git add .
GIT_AUTHOR_DATE="2027-01-08T09:12:00-05:00" GIT_COMMITTER_DATE="2027-01-08T09:12:00-05:00" \
  git commit -q -m "Add starting files"

echo "RAD-04,Handheld radio set 4,equipment" >> resources.csv
git add resources.csv
GIT_AUTHOR_DATE="2027-01-08T09:20:00-05:00" GIT_COMMITTER_DATE="2027-01-08T09:20:00-05:00" \
  git commit -q -m "Add handheld radio set 4"

python3 - <<'PY'
from pathlib import Path
p = Path("kitbook.py")
s = p.read_text()
s = s.replace(
    "    end = date.fromisoformat(end_text)\n",
    "    end = date.fromisoformat(end_text)\n"
    "    if end < start:\n"
    "        print(\"The end date cannot be before the start date.\")\n"
    "        return 1\n",
)
p.write_text(s)
PY
git add kitbook.py
GIT_AUTHOR_DATE="2027-01-08T09:41:00-05:00" GIT_COMMITTER_DATE="2027-01-08T09:41:00-05:00" \
  git commit -q -m "Reject bookings that end before they start"

mkdir -p "$OUT"
ls -A1 > "$OUT/folder.txt"
git log -1 --format='commit %H%nAuthor: %an <%ae>%nDate:   %ad%n%n    %s' --date=format:'%a %b %d %H:%M:%S %Y' HEAD~1 > "$OUT/commit.txt"
git log --oneline > "$OUT/log_oneline.txt"
git log --reverse --format='%h %s' > "$OUT/log_reverse.txt"
echo "Example outputs written to $OUT"
