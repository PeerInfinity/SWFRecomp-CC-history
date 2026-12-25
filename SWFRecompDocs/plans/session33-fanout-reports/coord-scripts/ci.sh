#!/bin/bash
# ci.sh <message file>: plain commit of what is staged, with the trailer
{ cat "$1"; printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_018CoDi5WmmACnG9jsEnnw7H\n'; } | git commit -q -F - && git log --oneline -1
