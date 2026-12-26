#!/usr/bin/env python3
"""AVM2 bench: 40 columns of 40 sprites with a drawn square each (a quarter of them inside three
more sprites), the mouse moving in every frame, one mouseMove listener on the stage.
Usage (from the repository root): make_bench_avm2.py OUTDIR [FRAMES]"""
import json
import sys
from pathlib import Path
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
from abcasm import Movie  # noqa: E402

FRAMES = int(sys.argv[2]) if len(sys.argv) > 2 else 40
m = Movie(version=15, base='flash.display.MovieClip')
h = m.method('onMove', params=1)
h.trace('move', lambda: h.get(1).op('getproperty', 'target').op('getproperty', 'name'))
h.op('returnvoid')
c = m.iinit
COL, ROW, SPR, HOLD, UP = 1, 2, 3, 4, 5


def make(var):
    c.op('findpropstrict', 'flash.display.Sprite').op('constructprop', 'flash.display.Sprite', 0).set(var)


def add(parent, child):
    c.get(parent).get(child).op('callpropvoid', 'addChild', 1)


def graphics(name, *args):
    c.get(SPR).op('getproperty', 'graphics')
    for a in args:
        c.push(a)
    c.op('callpropvoid', name, len(args))


c.push(0).set(COL)
c.loop('col')
c.push(0).set(ROW)
make(HOLD)
c.get(HOLD).set(UP)
add(0, HOLD)
for _ in range(2):
    make(SPR)
    add(UP, SPR)
    c.get(SPR).set(UP)
c.loop('row')
make(SPR)
graphics('beginFill', 0x336699)
graphics('drawRect', 0, 0, 8, 7)
graphics('endFill')
c.get(SPR).get(COL).push(10).op('multiply').op('setproperty', 'x')
c.get(SPR).get(ROW).push(9).op('multiply').op('setproperty', 'y')
c.get(ROW).push(10).op('iflt', 'deep')
add(0, SPR)
c.op('jump', 'next')
c.at('deep')
add(UP, SPR)
c.at('next')
c.get(ROW).op('increment_i').op('convert_i').set(ROW)
c.get(ROW).push(40).op('iflt', 'row')
c.get(COL).op('increment_i').op('convert_i').set(COL)
c.get(COL).push(40).op('iflt', 'col')
c.get(0).op('getproperty', 'stage').push('mouseMove').get(0).op('getproperty', 'onMove')
c.op('callpropvoid', 'addEventListener', 2)
c.trace('children', lambda: c.get(0).op('getproperty', 'numChildren'))
out = Path(sys.argv[1]) / 'sprites_1600'
out.mkdir(parents=True, exist_ok=True)
m.save(out / 'test.swf', w=400, h=360)
ev = [{'type': 'Wait'}, {'type': 'Wait'}]
for i in range(FRAMES):
    ev += [{'type': 'MouseMove', 'pos': [20 + 9 * i % 370, 20 + 37 * i % 320]}, {'type': 'Wait'}]
(out / 'input.json').write_text(json.dumps(ev))
(out / 'test.toml').write_text(f'num_frames = {FRAMES + 3}\n')
(out / 'output.txt').write_text('')
