#!/usr/bin/env python3
"""Total instructions of a list of rows, and the functions that are called most over all of them.

    python3 profile_rows.py REPO_ROOT TESTS_DIR LIST.txt WORK_DIR OUT.json
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cgbuild  # noqa: E402

root, tests, lst, work, out = (Path(x).resolve() for x in sys.argv[1:6])
tot, calls, rows, traces = Counter(), Counter(), {}, {}
for name in lst.read_text().split():
    b = work / name
    try:
        cgbuild.build(root, tests / name, b)
        prof, traces[name] = cgbuild.callgrind(b, 60)
    except Exception as e:
        print('SKIP', name, type(e).__name__, str(e)[:80], flush=True)
        continue
    text = prof.read_text(errors='replace')
    names, cur, cfn, skip = {}, None, None, False
    for line in text.splitlines():
        g = re.match(r'(c?)fn=\((\d+)\)(?: (.*))?', line)
        if g:
            if g[3]:
                names[g[2]] = g[3]
            if g[1]:
                cfn = names[g[2]]
            else:
                cur = names[g[2]]
        elif line.startswith('calls='):
            if re.match(r'abc\d+_m\d', cur or ''):       # calls made by generated code only
                calls[cfn] += int(line[6:].split()[0])
            skip = True                                   # the next line is the callee's inclusive cost
        elif skip:
            skip = False
        elif re.match(r'[+\-*\d]', line):
            tot[cur] += int(line.split()[1])
    rows[name] = int(re.search(r'^(?:summary|totals): (\d+)', text, re.M)[1])
    print('%-45s %14d' % (name, rows[name]), flush=True)
    for f in b.iterdir():
        if f.is_file():
            f.unlink()
json.dump(dict(rows=rows, self=dict(tot.most_common(300)), calls=dict(calls.most_common(300)), traces=traces),
          open(out, 'w'), indent=1)
