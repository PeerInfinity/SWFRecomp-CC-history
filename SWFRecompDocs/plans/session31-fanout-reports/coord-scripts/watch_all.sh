#!/bin/bash
# one light watcher: exits on the first finished run (args) or final worker report
cd ~/CC/SWFRecomp-CC; RD=SWFRecompDocs/plans/session31-fanout-reports
while true; do out=""
 for r in "$@"; do s=$(gh run view $r --json status,conclusion -q '.status+" "+.conclusion' 2>/dev/null); case "$s" in completed*) out="$out run:$r:${s#* }";; esac; done
 for s in $(grep -vFxf $SP/delivered $SP/slugs); do git fetch -q origin fanout/$s:refs/remotes/origin/fanout/$s 2>/dev/null || continue
  t=$(git show origin/fanout/$s:$RD/$s-report.md 2>/dev/null) || continue
  head -1 <<<"$t" | grep -qiE "interim|in progress" && continue; grep -qE '__[A-Z_]{4,}__|_PLACEHOLDER|@[A-Z][A-Z0-9_]{2,}@' <<<"$t" && continue
  git cat-file -e origin/fanout/$s:$RD/$s.patch 2>/dev/null || continue; echo $s >> $SP/delivered; out="$out report:$s"; done
 [ -n "$out" ] && { echo "$out"; exit 0; }; sleep 90; done
