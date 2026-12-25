"""Native instance members that no Flash capture covers yet.  python3 mk_probe.py  (writes probe_v*.swf beside it)

One script, SWF 6, 7, 8, 9, 10 and 15 (the version byte is the only difference).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from avm1asm import *  # noqa

NEWM = op(0x53)
def setv(n, code): return push(n) + code + SETVAR
def new(x, *a): return push(*reversed(a), len(a), x) + NEWOBJ if a else push(0, x) + NEWOBJ
def new_path(p):
    o, _, m = p.rpartition('.')
    return push(0) + get(o) + push(m) + NEWM
def tail(v, code): return trace_concat(v + ' ', code + TYPEOF, ' ', code)
def m(t, f, *a): return callm(t, f, *a, keep=True)

def script():
    b = []
    # 1. a script's own Color.prototype.getRGB, set before the first `new Color`
    b.append(deffunc2('own', [], push('own') + RETURN))
    # (the native methods are locked, so a plain write is refused; ASSetPropFlags unlocks them)
    same = lambda: get('Color.prototype.getRGB') + get('own') + op(0x66)
    write = get('Color.prototype') + push('getRGB') + get('own') + SETMEM
    b.append(write + trace_concat('Color locked write holds ', same()))
    b.append(push(7, 0, NULL) + get('Color.prototype') + push(4, 'ASSetPropFlags') + CALLF + POP)
    b.append(write + trace_concat('Color unlocked write holds ', same()))
    b.append(get('Color.prototype') + push('getTransform') + op(0x3a) + POP)   # delete
    b.append(callm('_root', 'createEmptyMovieClip', 'k', 1) + setv('c', get('k') + push(1, 'Color') + NEWOBJ))
    b.append(tail('Color getRGB', m('c', 'getRGB')) + tail('Color setRGB', get('c.setRGB')))
    b.append(tail('Color getTransform', get('c.getTransform')) + trace_concat('Color write still holds ', same()))
    b.append(tail('Color target', get('c.target')))
    # 2. NetConnection
    b.append(setv('nc', new('NetConnection')))
    b += [tail('NetConnection ' + n, get('nc.' + n)) for n in ('contentType', 'isConnected', 'uri')]
    # 3. FileReferenceList
    b.append(setv('fl', new_path('flash.net.FileReferenceList')))
    b.append(tail('FileReferenceList fileList', get('fl.fileList')) + tail('FileReferenceList fileList.length', get('fl.fileList.length')))
    # 4. XMLSocket.timeout
    b.append(setv('xs', new('XMLSocket')) + tail('XMLSocket timeout', get('xs.timeout')))
    # 5. flash.automation.Configuration
    b.append(setv('ac', new_path('flash.automation.Configuration')))
    b.append(tail('Configuration valueOf', m('ac', 'valueOf')) + tail('Configuration toString', m('ac', 'toString')))
    # 6. XMLNode with 0, 1 and 2 arguments
    for n, a in ((0, ()), (1, (1,)), (2, (1, 'q'))):
        b.append(setv('xn', new('XMLNode', *a)))
        b.append(tail('XMLNode/%d toString' % n, m('xn', 'toString')) + tail('XMLNode/%d nodeType' % n, get('xn.nodeType')))
    b.append(trace_concat('done'))
    return b

for v in (6, 7, 8, 9, 10, 15):
    open(os.path.join(HERE, 'probe_v%d.swf' % v), 'wb').write(
        swf(v, b'', [b''.join(doaction(x) for x in script()) + doaction(STOP)], w=200, h=150))
