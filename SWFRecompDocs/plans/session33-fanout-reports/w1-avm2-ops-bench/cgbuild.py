"""Build one test like verify_output.py (no-graphics), several compiles at a time, with the generated ABC files at
-O1 (the ABC_OPT default of scripts/build_wasm_avm2.sh and wasm_wrappers/bundle/build.sh), and run it under callgrind.
"""
import os
import subprocess as real
import sys
import types
from concurrent.futures import ThreadPoolExecutor

JOBS = int(os.environ.get('CG_JOBS', '4'))
extra = []
pending = []
vo = None


class Done:
    def __init__(self, stderr=b'', rc=0):
        self.err, self.returncode = stderr, rc

    def communicate(self, timeout=None):
        return b'', self.err


def popen(cmd, **kw):
    if cmd[0] == 'bash':                                 # the recompiler
        return real.Popen(cmd, **kw)
    if '-c' in cmd:                                      # a compile: queue it
        src = cmd[cmd.index('-c') + 1]
        if src.startswith('abc'):
            cmd = ['-O1' if a == '-O2' else a for a in cmd]
        pending.append((cmd + extra, kw['cwd'], kw.get('env')))
        return Done()
    with ThreadPoolExecutor(JOBS) as ex:                 # the link: run the queue first
        rs = list(ex.map(lambda p: real.run(p[0], cwd=p[1], env=p[2], capture_output=True), pending))
    for r in rs:
        if r.returncode:
            return Done(r.stderr, 1)
    return real.Popen(cmd, **kw)


def build(root, movie, bdir, defs=(), frames=None):
    global vo
    if vo is None:
        sys.path.insert(0, str(root / 'ruffle-tests'))
        import verify_output
        vo = verify_output
        ns = {k: getattr(real, k) for k in dir(real) if not k.startswith('__')}
        ns['Popen'] = popen
        vo.subprocess = types.SimpleNamespace(**ns)
    extra[:] = defs
    pending.clear()
    bdir.mkdir(parents=True, exist_ok=True)
    for f in bdir.glob('*.[cho]'):
        f.unlink()
    ok, err = vo.recompile_swf(movie, force=True)
    assert ok, err
    ok, err = vo.compile_native(movie, frames or vo.get_num_frames(movie, 0), bdir)
    assert ok, err


def callgrind(bdir, timeout=900):
    prof = bdir / 'cg.out'
    r = real.run(['valgrind', '--tool=callgrind', f'--callgrind-out-file={prof}', './test_run'], cwd=bdir,
                 capture_output=True, text=True, timeout=timeout, errors='replace')
    return prof, r.stdout


def annotate(prof, inclusive):
    return real.run(['callgrind_annotate', '--inclusive=' + ('yes' if inclusive else 'no'), '--threshold=100',
                     '--auto=no', str(prof)], capture_output=True, text=True).stdout
