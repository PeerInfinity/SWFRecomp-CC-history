#!/bin/bash
# watch_req.sh <slug>...: exits once a slug's branch has a report whose oracle-request section differs from the one seen before ($S/req.<slug>)
S=/tmp/claude-1000/s/376031741925/scratchpad; R=SWFRecompDocs/plans/session33-fanout-reports; cd ~/CC/SWFRecomp-CC
while true; do h=0; for s in "$@"; do git fetch -q --no-write-fetch-head origin fanout/$s:refs/remotes/origin/fanout/$s 2>/dev/null || continue
 q=$(git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | sed -n '/LOCAL ORACLE REQUESTS/,/^## New/p'); [ -n "$q" ] || continue
 [ "$q" = "$(cat $S/req.$s 2>/dev/null)" ] || { echo "$q" > $S/req.$s; echo "$q" | sed '0,/^## LOCAL ORACLE REQUESTS/d' | grep -m1 . | grep -qiE '^none' || { echo "$s asks for captures"; h=1; }; }; done; [ $h = 1 ] && exit 0; sleep 150; done
