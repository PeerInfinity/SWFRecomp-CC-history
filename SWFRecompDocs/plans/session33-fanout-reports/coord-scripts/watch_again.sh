#!/bin/bash
# watch_again.sh: exits once a slug of $S/again (lines "slug ORDINAL") has a report whose first 3 lines say "<ORDINAL> DELIVERY" and are not interim; that line moves to $S/again.done
S=/tmp/claude-1000/s/376031741925/scratchpad; R=SWFRecompDocs/plans/session33-fanout-reports; cd ~/CC/SWFRecomp-CC; touch $S/again.done
while true; do hit=0
  while read s o; do grep -qxF "$s $o" $S/again.done && continue
    git fetch -q --no-write-fetch-head origin fanout/$s:refs/remotes/origin/fanout/$s 2>/dev/null
    h=$(git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | head -8)
    grep -qi "$o DELIVERY" <<< "$h" && ! head -1 <<< "$h" | grep -qi interim && ! grep -qiE 'status:[ *]*interim|delivery\**:? in work|only its probes|\([ *]*interim[ *]*\)|delivery[*]*, [*]*interim' <<< "$h" && { echo "$s $o" | tee -a $S/again.done; hit=1; }
  done < $S/again
  [ $hit = 1 ] && exit 0; sleep 120
done
