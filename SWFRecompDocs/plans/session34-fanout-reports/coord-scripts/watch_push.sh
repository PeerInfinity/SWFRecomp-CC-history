#!/bin/bash
# watch_push.sh <state file>: exits when any fanout/* branch has a new tip; prints slug, the report's first lines and its oracle requests. Run from the main repo.
R=SWFRecompDocs/plans/session34-fanout-reports; touch $1
while true; do
  new=$(git ls-remote origin 'refs/heads/fanout/*' 2>/dev/null | sort | comm -13 <(sort $1) -)
  if [ -n "$new" ]; then
    while read sha ref; do s=${ref#refs/heads/fanout/}
      git fetch -q --no-write-fetch-head origin $ref:refs/remotes/origin/fanout/$s
      grep -v "$ref\$" $1 > $1.t; printf '%s\t%s\n' $sha $ref >> $1.t; mv $1.t $1
      echo "== $s ${sha:0:9} $(git log -1 --format=%s $sha)"
      git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | head -5 | cut -c1-300
      git show origin/fanout/$s:$R/$s-report.md 2>/dev/null | sed -n '/LOCAL ORACLE REQUESTS/,$p' | head -30 | cut -c1-400
    done <<< "$new"; exit 0
  fi; sleep 90
done
