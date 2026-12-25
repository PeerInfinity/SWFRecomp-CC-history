#!/usr/bin/env python3
"""Size of the generated C and of its objects, for clean master and the patched tree, over a list of rows.

    python3 sizes.py BASE_ROOT NEW_ROOT WORK_DIR ROW ...        (ROW = suite/test, mirrored in both trees)

native = gcc -O1; wasm = clang --target=wasm32 -O1, function code section only (no emscripten in this box: the
libc headers are the host's, which is enough to compile, not to link). Seconds are clang's, one file at a time.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

base, new, work = (Path(x).resolve() for x in sys.argv[1:4])
(work / 'stub/gnu').mkdir(parents=True, exist_ok=True)       # glibc's header for an ABI that is not installed
(work / 'stub/gnu/stubs-x32.h').write_text('')


def code_section(path):
    b, i = path.read_bytes(), 8

    def leb(i):
        r = s = 0
        while True:
            r |= (b[i] & 127) << s
            s += 7
            i += 1
            if b[i - 1] < 128:
                return r, i
    while i < len(b):
        kind = b[i]
        n, i = leb(i + 1)
        if kind == 10:
            return n
        i += n
    return 0


print('%-52s %10s %10s %10s %7s' % ('row', 'C', 'native', 'wasm', 'clang s'))
for row in sys.argv[4:]:
    for tag, root in (('base', base), ('new', new)):
        d = work / tag / row.replace('/', '_')
        d.mkdir(parents=True, exist_ok=True)
        (d / 'test.swf').write_bytes((root / 'ruffle-tests/tests/swfs' / row / 'test.swf').read_bytes())
        sys.path.insert(0, str(root / 'ruffle-tests'))
        import verify_output as vo
        subprocess.run([str(root / 'SWFRecomp/build/SWFRecomp'), str(vo.RECOMP_CONFIG)], cwd=d, check=True,
                       capture_output=True)
        c = d / 'RecompiledABC/abc0_methods.c'
        inc = [f'-I{root}/SWFModernRuntime/include' + x for x in ('', '/actionmodern', '/libswf', '/memory')]
        common = ['-O1', '-w', '-std=c17', '-fno-strict-aliasing', '-DNO_GRAPHICS', '-D_POSIX_C_SOURCE=200809L',
                  f'-I{c.parent}', f'-I{root}/SWFModernRuntime/lib/c-hashmap', *inc, '-c', str(c)]
        subprocess.run(['gcc', *common, '-o', str(d / 'n.o')], check=True)
        t = time.time()
        subprocess.run(['clang', '--target=wasm32', '-isystem', '/usr/include', '-isystem',
                        '/usr/include/x86_64-linux-gnu', '-D__x86_64__', f'-I{work}/stub', *common, '-o', str(d / 'w.o')], check=True)
        t = time.time() - t
        nat = int(subprocess.run(['size', str(d / 'n.o')], capture_output=True, text=True).stdout.split('\n')[1].split()[0])
        print('%-52s %10d %10d %10d %7.1f' % (row + ' ' + tag, c.stat().st_size, nat, code_section(d / 'w.o'), t), flush=True)
