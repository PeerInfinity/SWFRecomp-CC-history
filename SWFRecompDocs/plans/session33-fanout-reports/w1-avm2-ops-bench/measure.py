#!/usr/bin/env python3
"""Instructions per loop iteration of the micro movie (callgrind), and code sizes.

    python3 measure.py REPO_ROOT MOVIE_DIR BUILD_DIR OUT.json [ITERATIONS] [-DFLAG ...]

REPO_ROOT is the checkout to measure; the build is described in cgbuild.py.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cgbuild  # noqa: E402

root, movie, build, out = (Path(x).resolve() for x in sys.argv[1:5])
rest = sys.argv[5:]
N = int(rest[0]) if rest and rest[0].isdigit() else 2000
cgbuild.build(root, movie, build, [a for a in rest if a.startswith('-D')])
prof, trace = cgbuild.callgrind(build)
Path(str(out) + '.trace').write_text(trace)
incl = {}
for line in cgbuild.annotate(prof, True).splitlines():
    g = re.match(r'\s*([\d,]+)\s.*?\babc0_m(\d+)\b', line)
    if g:
        incl.setdefault(int(g[2]), int(g[1].replace(',', '')))
res = {}
for line in (movie / 'methods.txt').read_text().splitlines():
    k, name = line.split()
    res[name] = incl.get(int(k), 0) / N
size = {f.name: int(subprocess.run(['size', str(f)], capture_output=True, text=True).stdout.split('\n')[1].split()[0])
        for f in build.glob('*.o') if f.name.startswith(('abc0_', 'avm2_'))}
json.dump(dict(ir=res, c_bytes=(build / 'abc0_methods.c').stat().st_size, text=size), open(out, 'w'), indent=1)
print('empty loop %.1f | methods.c %d B, methods.o text %d B, avm2_*.o text %d B' % (
    res['empty'], (build / 'abc0_methods.c').stat().st_size, size['abc0_methods.o'],
    sum(v for k, v in size.items() if k.startswith('avm2_'))))
for k, v in res.items():
    print('%-24s %8.1f  net %8.1f' % (k, v, v - res['empty']))
