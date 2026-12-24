#!/bin/bash
# args: branch-slug:report-slug ... ; exits on the first delivered second report
cd ~/CC/SWFRecomp-CC; D=SWFRecompDocs/plans/session31-fanout-reports
while true; do for x in "$@"; do b=${x%%:*}; r=${x#*:}; git fetch -q origin fanout/$b:refs/remotes/origin/fanout/$b 2>/dev/null || true
 t=$(git show origin/fanout/$b:$D/$r-report.md 2>/dev/null) || continue
 head -1 <<<"$t" | grep -qiE 'interim|in progress' && continue
 git cat-file -e origin/fanout/$b:$D/$r.patch 2>/dev/null && { echo "delivered: $x"; exit 0; }; done; sleep 90; done
