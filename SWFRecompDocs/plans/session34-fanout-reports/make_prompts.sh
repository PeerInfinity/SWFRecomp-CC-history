#!/bin/bash
# make_prompts.sh <wave number>: prompts/<slug>.txt from the implementation header and briefs/w<wave>-*.md. Run in the session dir.
T=../../../../SWFRecomp-CC/tools/coord/templates/_w2_header.txt
for b in briefs/w$1-*.md; do s=$(basename $b .md)
 { sed "s/SLUG/$s/g; s/sessionN/session34/g; s/session N/session 34/g; s/#K/#26/g; s/wave 2 (IMPLEMENTATION)/wave $1 (IMPLEMENTATION)/" $T
   echo "Paths without a session number are in \`/root/history/SWFRecompDocs/plans/session34-fanout-reports/\`; reports of session 33 (\`w1-...\` to \`w7-...\` named with it) in \`session33-fanout-reports/\` beside it. Your *before* leg is \`origin/master\` as you fetch it. Push an interim commit before any run longer than half an hour, and hand in an interim state within two hours. The report opens with the verdicts. Never delete files: \`rm\` on a path with a shell variable raises a permission prompt that nobody answers and stops you for good; use new directories."
   echo; cat $b; } > prompts/$s.txt; done; ls prompts | wc -l
