"""The same script as a root movie and as a child of the other version group: same output.
  python3 mk_differential.py OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from avm1asm import *  # noqa
from mk_identity import setv, new_by_name
NEWOBJ_ = NEWOBJ
def new(x, *a): return push(*reversed(a), len(a), x) + NEWOBJ if a else push(0, x) + NEWOBJ
def setm(path, m, code): return get(path) + push(m) + code + SETMEM
def m(t, f, *a): return callm(t, f, *a, keep=True)
def script():
    b = []
    T = lambda *p: b.append(trace_concat(*p))
    b.append(setv('x', new('XML', '<a b="1"><c>hi</c><d/></a>')))
    T('xml ', m('x', 'toString'), ' ', get('x.firstChild.nodeName'), ' ', get('x.firstChild.attributes.b'), ' ', get('x.firstChild.childNodes.length'))
    b.append(callm('x.firstChild', 'appendChild', 1) + setv('n', m('x', 'createElement', 'zz')) + push('0') + POP)
    b.append(get('n') + push(1) + get('x.firstChild') + push('appendChild') + CALLM + POP)
    T('xml+ ', m('x', 'toString'), ' last=', get('x.firstChild.lastChild.nodeName'))
    b.append(setv('y', new('XMLNode', 1, 'q')) + setm('y', 'nodeName', push('r')))
    T('node ', m('y', 'toString'), ' ', get('y.nodeType'))
    b.append(setv('d', new('Date', 2001, 1, 3)) + callm('d', 'setFullYear', 2010))
    T('date ', m('d', 'getFullYear'), ' ', m('d', 'getMonth'), ' ', m('d', 'getDate'), ' ', get('d') + TYPEOF, ' ', get('d'))
    b.append(setv('f', new('TextFormat', 'Arial', 12)) + setm('f', 'bold', push(True)))
    T('fmt ', get('f.font'), ' ', get('f.size'), ' ', get('f.bold'), ' ', get('f.color'))
    b.append(callm('this', 'createTextField', 't', 5, 0, 0, 100, 20) + setm('t', 'text', push('hello')))
    b.append(get('f') + push(1) + get('t') + push('setTextFormat') + CALLM + POP)
    T('tf ', get('t.text'), ' ', get('t.length'), ' ', get('t.type'), ' ', m('t', 'getDepth'), ' ', get('t') + push('TextField') + GETVAR + op(0x54))
    b.append(setv('tt', new('TextField')))
    T('newtf ', get('tt') + TYPEOF, ' ', get('tt') + push('TextField') + GETVAR + op(0x54))
    b.append(setv('lv', new('LoadVars')) + callm('lv', 'decode', 'a=1&b=2'))
    T('lv ', get('lv.a'), get('lv.b'), ' ', m('lv', 'toString'))
    b.append(setv('s', new('Sound')) + callm('s', 'setVolume', 40) + callm('s', 'setPan', 7))
    T('sound ', m('s', 'getVolume'), ' ', m('s', 'getPan'))
    b.append(callm('this', 'createEmptyMovieClip', 'k', 9) + push(0x112233) + push(1) + push(0) + push('0') + POP + POP + POP + POP)
    b.append(setv('co', get('k') + push(1, 'Color') + NEWOBJ) + callm('co', 'setRGB', 0x112233))
    T('color ', m('co', 'getRGB'))
    b.append(setv('a', new('Array', 3, 1, 2)) + callm('a', 'sort') + callm('a', 'push', 9))
    T('array ', get('a'), ' ', get('a.length'), ' ', m('a', 'join', '-'), ' ', get('Array.NUMERIC'))
    b.append(setv('st', new('String', 'abc')) + setv('nu', new('Number', 5)) + setv('bo', new('Boolean', True)) + setv('ob', new('Object')))
    T('wrap ', m('st', 'charAt', 1), ' ', get('st.length'), ' ', m('nu', 'toString', 2), ' ', m('bo', 'toString'), ' ', get('ob'), ' ', get('Number.MAX_VALUE'))
    T('str ', push('abc') + push('toUpperCase') + GETMEM + TYPEOF, ' ', setv('lit', push('abc')) + m('lit', 'toUpperCase'), ' ', m('String', 'fromCharCode', 65))
    b.append(setv('e', new('Error', 'boom')))
    T('err ', get('e'), ' ', get('e.message'), ' ', get('e.name'))
    b.append(setv('mcl', new('MovieClipLoader')) + setv('cm', new('ContextMenu')) + setv('so', m('SharedObject', 'getLocal', 'zz')))
    T('misc ', get('mcl') + push('loadClip') + GETMEM + TYPEOF, ' ', get('cm') + push('copy') + GETMEM + TYPEOF, ' ', get('so') + TYPEOF, ' ', get('so.data') + TYPEOF)
    b.append(setv('nc', new('NetConnection')) + callm('nc', 'connect', NULL) + setv('ns', get('nc') + push(1, 'NetStream') + NEWOBJ))
    T('net ', get('nc.isConnected'), ' ', get('ns') + push('play') + GETMEM + TYPEOF, ' ', get('ns.time'))
    b.append(callm('AsBroadcaster', 'initialize', 0) + setv('bc', new('Object')) + get('bc') + push(1) + get('AsBroadcaster') + push('initialize') + CALLM + POP)
    T('bc ', get('bc.addListener') + TYPEOF, ' ', get('bc._listeners.length'), ' ', callf('parseInt', '12px', keep=True), ' ', callf('escape', 'a b', keep=True))
    # an extension of a native prototype reaches instances and literals of this movie
    for c, v in (('Date', 'd'), ('XML', 'x'), ('XMLNode', 'y'), ('TextFormat', 'f'), ('TextField', 't'), ('LoadVars', 'lv'), ('Sound', 's'),
                 ('Color', 'co'), ('Array', 'a'), ('String', 'lit'), ('Object', 'ob'), ('MovieClip', 'k'), ('Error', 'e')):
        b.append(setm(c + '.prototype', 'zq', push('ext' + c)))
        T('ext %s ' % c, get(v + '.zq'))
        b.append(get(c + '.prototype') + push('zq') + op(0x3a) + POP)
    T('done')
    return b
def child(ver, b): return swf(ver, b'', [b''.join(doaction(x) for x in b) + doaction(STOP)], w=200, h=150)
def main():
    out = sys.argv[1]; bl = script()
    loader = doaction(callm('_root', 'createEmptyMovieClip', 'c', 1) + callm('c', 'loadMovie', 'child.swf'))
    for v, rv in ((8, 6), (6, 8)):
        for d, files in (('same_v%d' % v, {'test.swf': swf(v, b'', [loader] + [b''] * 8 + [doaction(STOP)], w=200, h=150), 'child.swf': child(v, bl)}),
                         ('other_v%d' % v, {'test.swf': swf(rv, b'', [loader] + [b''] * 8 + [doaction(STOP)], w=200, h=150), 'child.swf': child(v, bl)})):
            os.makedirs(os.path.join(out, d), exist_ok=True)
            for n, c in files.items(): open(os.path.join(out, d, n), 'wb').write(c)
            open(os.path.join(out, d, 'test.toml'), 'w').write('num_ticks = 12\n'); open(os.path.join(out, d, 'output.txt'), 'w').write('')
if __name__ == '__main__': main()
