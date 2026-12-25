#!/usr/bin/env python3
"""python3 gate_diff.py BASE.json NEW.json : rows whose status, output or pictures differ."""
import json
import sys
from collections import Counter

a, b = (json.load(open(x)) for x in sys.argv[1:3])
names = sorted(set(a['status']) | set(b['status']))
bad = [n for n in names if a['status'].get(n) != b['status'].get(n) or a['runs'].get(n) != b['runs'].get(n)]
pics = sum(1 for v in a['runs'].values() for e in v if str(e[0]).endswith('.png'))
print(len(names), 'rows,', pics, 'pictures;', dict(Counter(a['status'].values())), '; different:', len(bad))
for n in bad:
    print(' ', n, a['status'].get(n), b['status'].get(n), a['runs'].get(n), b['runs'].get(n))
