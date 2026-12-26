#!/bin/bash
# watch_news.sh <state file> <news dir>: watch_push.sh in a loop; returns only when a push brings a new status line or new oracle requests. Run from the main repo.
H=$(dirname "$0"); R=SWFRecompDocs/plans/session34-fanout-reports; mkdir -p "$2"
while true; do
  bash "$H/watch_push.sh" "$1" > "$2/last.txt"; news=0
  for s in $(grep -oE '^== [a-z0-9-]+' "$2/last.txt" | cut -c4-); do
    { git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | head -5; git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | sed -n '/LOCAL ORACLE REQUESTS/,$p'; } > "$2/$s.new"
    cmp -s "$2/$s.new" "$2/$s.old" || { news=1; echo "== $s"; cat "$2/$s.new" | cut -c1-600; }
    cp "$2/$s.new" "$2/$s.old"
  done
  [ $news = 1 ] && exit 0
done
