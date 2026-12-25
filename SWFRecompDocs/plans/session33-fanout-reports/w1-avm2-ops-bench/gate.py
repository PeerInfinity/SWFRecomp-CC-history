#!/usr/bin/env python3
"""verify_output.py over a list of rows, keeping the md5 of each run's raw output and of each picture.

    python3 gate.py REPO_ROOT SUITE LIST.txt OUT.json [verify_output options, e.g. --mode=graphics]
"""
import hashlib
import json
import sys
from pathlib import Path

root, suite, lst, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]).resolve()
sys.path.insert(0, str(root / 'ruffle-tests'))
import verify_output as vo  # noqa: E402

seen, cur = {}, [None]
rec, run = vo.recompile_swf, vo.run_binary
tests = root / 'ruffle-tests/tests/swfs' / suite


def recompile(test_dir, force=False):
    cur[0] = str(Path(test_dir).resolve().relative_to(tests.resolve()))
    return rec(test_dir, force=force)


def run_binary(build_dir, **kw):
    before = {f for f in build_dir.rglob('*') if f.is_file()}
    r = run(build_dir, **kw)
    text = r[0] if isinstance(r[0], bytes) else (r[0] or '').encode('utf-8', 'surrogateescape')
    e = seen.setdefault(cur[0], [])
    e.append([hashlib.md5(text).hexdigest(), r[1]])
    e += [[f.name, hashlib.md5(f.read_bytes()).hexdigest()] for f in sorted(build_dir.rglob('*'))
          if f.is_file() and f not in before]
    return r


vo.recompile_swf, vo.run_binary = recompile, run_binary
rep = str(out) + '.report'
sys.argv = ['verify_output.py', f'--tests-dir={tests}', '--recompile', '--verbose', f'--json={rep}', *sys.argv[5:],
            *['--test=' + t for t in lst.read_text().split()]]
try:
    vo.main()
except SystemExit:
    pass
status = {t['test']: t['status'] for t in json.load(open(rep)).get('tests', [])}
json.dump(dict(status=status, runs=seen), open(out, 'w'), indent=1, sort_keys=True)
