#!/bin/bash
# push_caps.sh "<subject>" <path in the session dir>...: commit exactly these paths to the history repo and push
m=$1; shift; cd ~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session34-fanout-reports || exit
git add -- "$@"; git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_018CoDi5pJTWWMBxRMPFZxA5"; git push -q origin HEAD:master; git log --oneline -1; git status -sb | head -3
