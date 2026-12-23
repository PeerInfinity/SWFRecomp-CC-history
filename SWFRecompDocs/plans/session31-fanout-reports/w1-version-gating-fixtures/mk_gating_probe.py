#!/usr/bin/env python3
"""s31 w1-version-gating: FP32 probes for the min_swf column.

Usage: mk_gating_probe.py OUTDIR     (reads member_states.tsv next to this file)

presence.v{5..10}.swf   typeof of every non-function-object native member, one line per object
observers.v{5..10}.swf  what get / own / for..in / set / delete / call / ASSetPropFlags see on hidden members
mixed_v6root_v8child/   test.swf (SWF6) loads child.swf (presence at SWF8), then re-reads its own members
mixed_v7root_v6child/   the same with a SWF7 root and a SWF6 child
"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from avm1asm import *  # noqa

DELETE, ENUM, IF, JUMP = op(0x3a), op(0x46), 0x9d, 0x99
STORE0 = op(0x87, b'\0')
BITS = [0x80, 0x100, 0x400, 0x1000, 0x2000, 0x4000]

def setv(n, code): return push(n) + code + SETVAR
def setm(obj, m, code): return obj + push(m) + code + SETMEM
def T(*p): return trace_concat(*p)
def asn(a, b): return push(b, a, 2, 'ASnative') + CALLF
def flags(obj, name, on, off):
    return push(off, on, NULL if name is None else name) + obj + push(4, 'ASSetPropFlags') + CALLF + POP
def newobj(cls): return push(0) + get(cls) + push(UNDEF) + op(0x53)      # NewMethod(cls, undefined)

def load():
    objs = {}
    for l in open(os.path.join(HERE, 'member_states.tsv')).read().split('\n')[1:]:
        if not l: continue
        p, k = l.split('\t')[:2]
        objs.setdefault(p, []).append(k)
    out = []
    for p, ks in objs.items():
        if p == '_global' or p.startswith('_global.flash'): continue
        ks2 = ks if p.endswith('.prototype') else [k for k in ks if k not in ('__proto__', 'constructor', 'prototype')]
        # sections of plain function members carry nothing but __proto__ / constructor
        if ks2 and not (p.count('.') > 1 and set(ks2) <= {'__proto__', 'constructor'}): out.append((p[8:], ks2))
    return [(None, objs['_global'])] + out

def presence(tagname):
    code = []
    for p, ks in load():
        for i in range(0, len(ks), 12):          # short lines, short stacks
            parts = ['%s %s:' % (tagname, p or '(top)')]
            for k in ks[i:i + 12]:
                parts += [' ' + k + '=', (get(k) if p is None else get(p) + push(k) + GETMEM) + TYPEOF]
            code.append(T(*parts))
    return code

def own(p, m):        # hasOwnProperty is itself hidden at SWF5: borrow the native
    return (setm(get(p), 'zzh', asn(101, 5)) + push(m, 1) + get(p) + push('zzh') + CALLM + setv_top('r')
            + get(p) + push('zzh') + DELETE + POP)
def setv_top(n): return STORE0 + POP + push(n, Reg(0)) + SETVAR

def keys(var):        # for..in over the object in variable `var` -> variable ks
    body = push('ks') + push('ks') + GETVAR + push(Reg(0)) + ADD2 + push(',') + ADD2 + SETVAR
    test = STORE0 + push(NULL) + EQ2
    skip = len(body) + 5
    loop = test + op(IF, struct.pack('<h', skip)) + body
    loop += op(JUMP, struct.pack('<h', -(len(loop) + 5)))
    return setv('ks', push('')) + push(var) + ENUM + loop

def sweep(p, m):
    parts = ['  sweep %s.%s:' % (p, m), ' none=', get(p) + push(m) + GETMEM + TYPEOF]
    code = T(*parts)
    for b in BITS:
        code += flags(get(p), m, 0, b) + T('    clear %#x -> ' % b, get(p) + push(m) + GETMEM + TYPEOF)
    return code

WRITE = [('MovieClip.prototype', 'createEmptyMovieClip'), ('Object.prototype', 'addProperty'),
         ('MovieClip.prototype', 'getNextHighestDepth'), ('TextField.prototype', 'replaceText'),
         ('MovieClip.prototype', 'getRect'), ('TextField.prototype', 'sharpness'), ('textRenderer', 'maxLevel'),
         ('System.IME', 'setEnabled'), ('Stage', 'fullScreenWidth'), ('Microphone.prototype', 'setCodec')]
SWEEP = [('MovieClip.prototype', 'getDepth'), ('Object.prototype', 'watch'), ('MovieClip.prototype', 'getInstanceAtDepth'),
         ('PrintJob.prototype', 'send'), ('MovieClip.prototype', 'attachBitmap'), ('MovieClip.prototype', 'blendMode'),
         ('System.IME', 'getEnabled'), ('Stage', 'fullScreenHeight'), ('Stage', 'fullScreenSourceRect'), ('Stage', 'wmodeGPU'),
         ('Microphone.prototype', 'setEncodeQuality'), ('NetStream.prototype', 'getInfo'),
         ('Sound.prototype', 'areSoundsInaccessible')]

def observers():
    c = []
    # 1. clips and native instances, untouched prototypes
    for m in ('getRect', 'attachBitmap', 'getNextHighestDepth', 'getDepth', 'blendMode', 'cacheAsBitmap', 'filters',
              'transform', 'scale9Grid', 'opaqueBackground', 'scrollRect', 'tabIndex', '_lockroot'):
        c.append(T('clip typeof _root.%s=' % m, get('_root.' + m) + TYPEOF))
    c.append(T('clip call _root.getRect()=', callm('_root', 'getRect', keep=True) + TYPEOF,
               ' bare getRect()=', callf('getRect', keep=True) + TYPEOF))
    c.append(setm(get('_root'), 'blendMode', push('multiply')) + T('clip set blendMode -> ', get('_root.blendMode')))
    c.append(setm(get('_root'), 'cacheAsBitmap', push('W')) + T('clip set cacheAsBitmap W -> ', get('_root.cacheAsBitmap')))
    c.append(setm(get('_root'), 'opaqueBackground', push('W')) + T('clip set opaqueBackground W -> ', get('_root.opaqueBackground')))
    for cls, ms in (('MovieClipLoader', ('loadClip', 'addListener', '_listeners', 'toString', 'constructor')),
                    ('PrintJob', ('start', 'orientation', 'toString')), ('ContextMenu', ('copy', 'builtInItems', 'toString')),
                    ('ContextMenuItem', ('copy', 'caption', 'toString')), ('TextField.StyleSheet', ('setStyle', 'toString'))):
        c.append(setv('i', newobj(cls)))
        parts = ['new %s: typeof=' % cls, get('i') + TYPEOF, ' str=', get('i')]
        for m in ms: parts += [' %s=' % m, get('i') + push(m) + GETMEM + TYPEOF]
        c.append(T(*parts))
    c.append(setv('i', newobj('MovieClipLoader')) + setv('r', callm('i', 'addListener', 'x', keep=True)) + T('mcl.addListener() -> ', get('r')))
    # 2. a hidden slot on a prototype chain: shadow or see-through?
    for b in BITS:
        c.append(setv('far', newobj('Object')) + setm(get('far'), 'q', push('far'))
                 + setv('mid', newobj('Object')) + setm(get('mid'), '__proto__', get('far')) + setm(get('mid'), 'q', push('mid'))
                 + setv('nr', newobj('Object')) + setm(get('nr'), '__proto__', get('mid')) + flags(get('mid'), 'q', b, 0)
                 + T('chain bit %#x: mid.q=' % b, get('mid.q'), ' near.q=', get('nr.q'))
                 + setm(get('mid'), 'q', push('W')) + T('   script slot written: mid.q=', get('mid.q'))
                 + flags(get('mid'), 'q', 0, 0x400) + T('   then clear 0x400: mid.q=', get('mid.q')))
    # 3. for..in before / after an unhide
    for p in ('MovieClipLoader.prototype', 'textRenderer', 'Stage', 'System.security'):
        c.append(setv('e', get(p)) + keys('e') + T('keys %s: ' % p, get('ks')) + flags(get(p), None, 0, 1)
                 + keys('e') + T('keys %s unhidden: ' % p, get('ks')))
    # 4. own / inherited read / instance write / prototype write
    for p, m in WRITE:
        c.append(own(p, m) + setv('i', newobj('Object')) + setm(get('i'), '__proto__', get(p))
                 + T('%s.%s: get=' % (p, m), get(p) + push(m) + GETMEM + TYPEOF, ' own=', get('r'),
                     ' inherited=', get('i') + push(m) + GETMEM + TYPEOF)
                 + setm(get('i'), m, push('W')) + T('  inst write: ', get('i') + push(m) + GETMEM,
                                                    ' proto after: ', get(p) + push(m) + GETMEM + TYPEOF)
                 + setm(get(p), m, push('W')) + T('  proto write: ', get(p) + push(m) + GETMEM)
                 + flags(get(p), m, 0, 0x400) + T('  then clear 0x400: ', get(p) + push(m) + GETMEM))
    # 5. delete
    for p, m in (('System.security', 'allowInsecureDomain'), ('MovieClipLoader.prototype', 'loadClip'),
                 ('Stage', 'fullScreenHeight_none'), ('LocalConnection.prototype', 'isPerUser')):
        c.append(setv('d', get(p) + push(m) + DELETE) + own(p, m) + T('delete %s.%s -> ' % (p, m), get('d'), ' own after=', get('r')))
    # 6. which bits hide it
    for p, m in SWEEP: c.append(sweep(p, m))
    return c

def movie(ver, blocks):
    # one DoAction per block keeps every action list under 64 KB
    return swf(ver, b'', [b''.join(doaction(b) for b in blocks + [T('done')]) + doaction(STOP)], w=200, h=150)

def mixed(rootver):
    pick = [('MovieClip.prototype', m) for m in ('getRect', 'getNextHighestDepth', 'getDepth')] + \
           [('MovieClipLoader.prototype', 'loadClip'), ('textRenderer', 'maxLevel'), ('System.IME', 'setEnabled'), ('Stage', 'fullScreenWidth')]
    def rd(lbl): return b''.join(T('%s %s.%s=' % (lbl, p, m), get(p) + push(m) + GETMEM + TYPEOF) for p, m in pick) + T('%s flash=' % lbl, get('flash') + TYPEOF)
    f1 = doaction(rd('root before') + callm('_root', 'createEmptyMovieClip', 'c', 1) + callm('c', 'loadMovie', 'child.swf'))
    empty = [b''] * 8
    return swf(rootver, b'', [f1] + empty + [doaction(rd('root after') + T('root done') + STOP)], w=200, h=150)

def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    w = lambda n, b: open(os.path.join(out, n), 'wb').write(b)
    for v in (5, 6, 7, 8, 9, 10):
        w('presence.v%d.swf' % v, movie(v, presence('v%d' % v)))
        w('observers.v%d.swf' % v, movie(v, observers()))
    for rv, cv in ((6, 8), (7, 6)):
        d = 'mixed_v%droot_v%dchild' % (rv, cv)
        os.makedirs(os.path.join(out, d), exist_ok=True)
        w(d + '/test.swf', mixed(rv)); w(d + '/child.swf', movie(cv, presence('child-v%d' % cv)))
main()
