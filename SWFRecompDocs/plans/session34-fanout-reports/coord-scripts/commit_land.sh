#!/bin/bash
# commit_land.sh <scratch> <message file>: stages exactly the files of a landing, checks them and commits (no push)
cd ~/CC/SWFRecomp-CC; xargs git add -- < $1/files; git diff --cached --name-only | sort | diff - <(sort $1/files) || exit 1
~/CC/local-tools/check_personal_info.sh ~/CC/SWFRecomp-CC | tail -1; git commit -q -F $2 && git log --oneline -1
