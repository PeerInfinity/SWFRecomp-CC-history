#!/usr/bin/env python3
"""Two probes of AVM1 movies under an AVM2 Loader (no mouse).

child_goto   one child, four frames and a two-frame sprite; its root's
             onEnterFrame counts and jumps: gotoAndPlay(3) at 3,
             gotoAndStop(1) at 6, gotoAndStop(1) again at 8, play() at 10,
             gotoAndStop(4) at 12, a frame it is in at 14, nextFrame() after
             a gotoAndStop(2) at 16.
child_many   twenty loads of one child that traces its first two frames.

Usage: make_child_probes.py [outdir]   (default: beside this file)
Needs abcasm.py of ruffle-tests/tests/swfs/regression/_lib (ABCASM_DIR).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
LIB = os.environ.get('ABCASM_DIR') or os.path.join(
    HERE, '..', '..', '..', '..', 'ruffle-tests', 'tests', 'swfs', 'regression', '_lib')

spec = importlib.util.spec_from_file_location('small_asm', os.path.join(HERE, 'avm1asm.py'))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
sys.path.insert(0, os.path.abspath(LIB))
from abcasm import Movie  # noqa: E402



def when(n, body):
    """if (n == N) { body }"""
    code = a.get('n') + a.push(n) + a.EQ2 + a.op(0x12)          # not
    return code + a.op(0x9d, len(body).to_bytes(2, 'little')) + body


def go(meth, *args):
    return (a.push('-> %s %s' % (meth, ','.join(map(str, args)))) + a.TRACE
            + a.callm('_root', meth, *args)
            + a.trace_concat('now ', a.get('_root._currentframe')))


def child_goto():
    tick = (a.push('n') + a.get('n') + a.push(1) + a.ADD2 + a.SETVAR
            + a.trace_concat('tick ', a.get('n'), ' in ', a.get('_root._currentframe'))
            + when(3, go('gotoAndPlay', 3)) + when(6, go('gotoAndStop', 1))
            + when(8, go('gotoAndStop', 1)) + when(10, go('play'))
            + when(12, go('gotoAndStop', 4)) + when(14, go('gotoAndStop', 4))
            + when(16, go('gotoAndStop', 2) + go('nextFrame')))
    first = (a.get('_root') + a.push('onEnterFrame') + a.deffunc1('', [], tick) + a.SETMEM)
    init = a.get('n') + a.TYPEOF + a.push('undefined') + a.EQ2 + a.op(0x12)
    body = a.push('n', 0) + a.SETVAR + first
    init += a.op(0x9d, len(body).to_bytes(2, 'little')) + body
    kid = a.sprite(1, [a.doaction(a.push('sprite 1') + a.TRACE), a.doaction(a.push('sprite 2') + a.TRACE)])
    frames = [a.place(1, 1, 's') + a.doaction(a.push('frame 1') + a.TRACE + init)]
    frames += [a.doaction(a.push('frame %d' % i) + a.TRACE) for i in (2, 3, 4)]
    return a.swf(8, kid, frames, w=200, h=150, fps=24)


def parent(path, name, count):
    m = Movie(version=15, base='flash.display.Sprite')
    c = m.iinit
    for _ in range(count):
        c.op('findpropstrict', 'flash.display.Loader').op('constructprop', 'flash.display.Loader', 0)
        c.op('setlocal', 4)
        c.op('getlocal', 0).op('getlocal', 4).op('callpropvoid', 'addChild', 1)
        c.op('getlocal', 4)
        c.op('findpropstrict', 'flash.net.URLRequest').push(name).op('constructprop', 'flash.net.URLRequest', 1)
        c.op('callpropvoid', 'load', 1)
    m.save(path)


def write(name, child, count, ticks):
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'child.swf'), 'wb').write(child)
    parent(os.path.join(d, 'test.swf'), 'child.swf', count)
    open(os.path.join(d, 'test.toml'), 'w').write('num_ticks = %d\n' % ticks)


write('child_goto', child_goto(), 1, 26)
write('child_many', a.swf(8, b'', [
    a.doaction(a.trace_concat('one ', a.get('_root._url') + a.TYPEOF)),
    a.doaction(a.push('two') + a.TRACE + a.STOP)], w=200, h=150, fps=24), 20, 8)
