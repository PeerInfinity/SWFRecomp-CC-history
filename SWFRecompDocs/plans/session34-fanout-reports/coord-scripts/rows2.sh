#!/bin/bash
# rows2.sh <out dir> <mode options or ''> <list file>...: each line of a list is "<suite> <row>"; runs all rows 5 at a time under
# the CPU lock (first the recompiler is rebuilt); prints one short line per row: trace status, wrong channels / their limit
O=$1; export O M="$2"; shift 2; mkdir -p $O; cd ~/CC/SWFRecomp-CC; exec 9>/tmp/swfrecomp-cpu.lock; flock 9
cmake --build SWFRecomp/build -j4 2>&1 | grep -E 'error|Built' ; cat "$@" | sort -u > $O/rows.txt
one() { python3 ruffle-tests/verify_output.py --tests-dir=ruffle-tests/tests/swfs/$1 --test=$2 $M --recompile --json $O/${2//\//_}.json > $O/${2//\//_}.log 2>&1; }; export -f one
head -1 $O/rows.txt | xargs -L1 bash -c 'one $0 $1'; tail -n +2 $O/rows.txt | xargs -P5 -L1 bash -c 'one $0 $1'
python3 - $O <<'P'
import json,sys,os
O=sys.argv[1]
for l in open(O+'/rows.txt'):
    n=l.split()[1]
    try: d=json.load(open(f'{O}/{n.replace(chr(47),chr(95))}.json'))
    except Exception as e: print(n,'NO RESULT'); continue
    rows=d.get('results') or d.get('tests') or d; rows=rows if isinstance(rows,list) else list(rows.values())
    for r in rows:
        if not isinstance(r,dict): continue
        im=r.get('images') or r.get('image_results') or r.get('image_comparisons') or {}
        print(n,r.get('status'),*[f"{k}:{v.get('status')} {(v.get('stats') or {}).get('diff_channels')} off, max {v.get('max_diff')}, limit {[(c['tolerance'],c['outliers'],c['max_outliers']) for c in (v.get('stats') or {}).get('checks',[])]}" for k,v in im.items()])
P
