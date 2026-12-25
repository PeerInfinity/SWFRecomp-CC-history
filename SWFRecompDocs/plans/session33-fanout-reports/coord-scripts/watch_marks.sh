#!/bin/bash
# watch_marks.sh <slug>...: exits once a slug's branch report has no @@MARKER@@ and is not interim; prints that slug
R=SWFRecompDocs/plans/session33-fanout-reports; cd ~/CC/SWFRecomp-CC
while true; do for s in "$@"; do
  git fetch -q --no-write-fetch-head origin fanout/$s:refs/remotes/origin/fanout/$s 2>/dev/null
  r=$(git show origin/fanout/$s:$R/$s-report.md 2>/dev/null) || continue
  grep -q '@@[A-Z]*@@' <<< "$r" && continue; head -8 <<< "$r" | grep -qi interim && continue
  echo "$s complete at $(git rev-parse --short origin/fanout/$s)"; exit 0; done; sleep 120; done
